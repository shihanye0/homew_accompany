"""
认证相关API
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from ...database import get_db
from ...models.user import User
from ...schemas.user import UserCreate, UserResponse, Token, TokenData
from ...core.security import (
    verify_password,
    verify_password_async,
    get_password_hash,
    get_password_hash_async,
    create_access_token,
    decode_access_token
)
from ...utils.timezone import to_iso_local
from ...config import settings

router = APIRouter()

# OAuth2密码流
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_user_by_username(db: Session, username: str):
    """根据用户名获取用户"""
    return db.query(User).filter(User.username == username).first()


def get_user_by_phone(db: Session, phone: str):
    """根据手机号获取用户"""
    return db.query(User).filter(User.phone == phone).first()


async def authenticate_user(db: Session, username_or_phone: str, password: str):
    """
    验证用户（支持用户名或手机号登录）
    
    Args:
        username_or_phone: 用户名或手机号
        password: 密码
        
    Returns:
        User对象或False
    """
    # 先尝试用户名登录
    user = get_user_by_username(db, username_or_phone)
    
    # 如果用户名不存在，尝试手机号登录
    if not user:
        user = get_user_by_phone(db, username_or_phone)
    
    if not user:
        return False
    
    # 使用异步密码验证
    if not await verify_password_async(password, user.hashed_password):
        return False
    
    return user


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """获取当前用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
    
    user = get_user_by_username(db, username)
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前活跃用户"""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="用户已被禁用")
    return current_user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册
    
    Args:
        user_in: 用户注册信息
        db: 数据库会话
        
    Returns:
        UserResponse: 创建的用户信息
    """
    import time
    start_time = time.time()
    
    # 检查用户名是否已存在
    if get_user_by_username(db, user_in.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查手机号是否已存在
    if user_in.phone and get_user_by_phone(db, user_in.phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号已被注册"
        )
    
    # 使用异步密码哈希
    hashed_password = await get_password_hash_async(user_in.password)
    
    # 创建用户
    db_user = User(
        username=user_in.username,
        nickname=user_in.nickname or user_in.username,
        phone=user_in.phone,
        hashed_password=hashed_password
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # 记录性能日志
    duration = (time.time() - start_time) * 1000
    print(f"[性能] 注册端点耗时: {duration:.2f}ms")
    
    return db_user


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    response: Response = None,
    db: Session = Depends(get_db)
):
    """
    用户登录（支持用户名或手机号）

    Args:
        form_data: 登录表单数据（username字段可以是用户名或手机号）
        response: 用于设置cookie
        db: 数据库会话

    Returns:
        Token: 访问令牌
    """
    import time
    start_time = time.time()

    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名/手机号或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )

    # 清理该用户的未结束会话（防止异常退出导致的会话残留）
    from app.models.session import StudySession
    from datetime import datetime as dt

    stale_sessions = db.query(StudySession).filter(
        StudySession.user_id == user.id,
        StudySession.end_time == None
    ).all()

    if stale_sessions:
        for session in stale_sessions:
            session.end_time = dt.utcnow()
            session.duration = int((session.end_time - session.start_time).total_seconds())
            session.status = 'aborted'  # 标记为异常结束
            print(f"[登录清理] 结束用户 {user.id} 的未结束会话: {session.id}")

        db.commit()
        print(f"[登录清理] 共清理 {len(stale_sessions)} 个未结束会话")

    # 创建访问令牌（始终使用username作为sub）
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )

    # 【安全修复】设置HttpOnly cookie用于WebSocket认证
    if response:
        response.set_cookie(
            key="auth_token",
            value=access_token,
            httponly=True,
            secure=False,  # 本地开发设为False，生产环境应设为True
            samesite="lax",
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    # 记录性能日志
    duration = (time.time() - start_time) * 1000
    print(f"[性能] 登录端点耗时: {duration:.2f}ms")

    # 返回token和用户信息
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname,
            "phone": user.phone,
            "is_active": user.is_active,
            "created_at": to_iso_local(user.created_at)
        }
    }


@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """
    获取当前用户信息
    
    Args:
        current_user: 当前用户
        
    Returns:
        UserResponse: 用户信息
    """
    return current_user
