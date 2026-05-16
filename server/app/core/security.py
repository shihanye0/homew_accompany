"""
安全相关功能：密码加密、JWT Token生成与验证
"""

import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

from ..config import settings

logger = logging.getLogger(__name__)

# 密码加密上下文
# 使用10 rounds以提高性能(默认12 rounds太慢)
# 10 rounds在安全性和性能之间取得良好平衡
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=10  # 降低rounds以提高性能
)


class AsyncPasswordHasher:
    """
    异步密码哈希器
    
    使用线程池在后台执行CPU密集型的bcrypt操作,
    避免阻塞FastAPI的事件循环
    """
    
    def __init__(self, max_workers: int = 4):
        """
        初始化异步密码哈希器
        
        Args:
            max_workers: 线程池最大工作线程数
        """
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.pwd_context = CryptContext(
            schemes=["bcrypt"],
            deprecated="auto",
            bcrypt__rounds=10
        )
        logger.info(f"AsyncPasswordHasher initialized with {max_workers} workers")
    
    async def hash_password(self, password: str) -> str:
        """
        异步哈希密码
        
        Args:
            password: 明文密码
            
        Returns:
            哈希后的密码
            
        Raises:
            ValueError: 密码为空或格式错误
        """
        if not password:
            raise ValueError("密码不能为空")
        
        try:
            # 在线程池中执行CPU密集型操作
            hashed = await asyncio.to_thread(
                self.pwd_context.hash,
                password
            )
            return hashed
        except Exception as e:
            logger.error(f"密码哈希失败: {e}")
            raise
    
    async def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        异步验证密码
        
        Args:
            plain_password: 明文密码
            hashed_password: 哈希密码
            
        Returns:
            验证结果
        """
        if not plain_password or not hashed_password:
            return False
        
        try:
            # 在线程池中执行CPU密集型操作
            result = await asyncio.to_thread(
                self.pwd_context.verify,
                plain_password,
                hashed_password
            )
            return result
        except Exception as e:
            logger.error(f"密码验证失败: {e}")
            return False
    
    def shutdown(self):
        """关闭线程池"""
        self.executor.shutdown(wait=True)
        logger.info("AsyncPasswordHasher shutdown")


# 创建全局异步哈希器实例
async_hasher = AsyncPasswordHasher(max_workers=4)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码(同步版本,保持向后兼容)
    
    Args:
        plain_password: 明文密码
        hashed_password: 哈希密码
        
    Returns:
        bool: 密码是否匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


async def verify_password_async(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码(异步版本)
    
    Args:
        plain_password: 明文密码
        hashed_password: 哈希密码
        
    Returns:
        bool: 密码是否匹配
    """
    if settings.ENABLE_ASYNC_HASH:
        return await async_hasher.verify_password(plain_password, hashed_password)
    else:
        return verify_password(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    生成密码哈希(同步版本,保持向后兼容)
    
    Args:
        password: 明文密码
        
    Returns:
        str: 哈希密码
    """
    return pwd_context.hash(password)


async def get_password_hash_async(password: str) -> str:
    """
    生成密码哈希(异步版本)
    
    Args:
        password: 明文密码
        
    Returns:
        str: 哈希密码
    """
    if settings.ENABLE_ASYNC_HASH:
        return await async_hasher.hash_password(password)
    else:
        return get_password_hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    创建访问令牌
    
    Args:
        data: 要编码的数据
        expires_delta: 过期时间增量
        
    Returns:
        str: JWT Token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    解码访问令牌
    
    Args:
        token: JWT Token
        
    Returns:
        Optional[dict]: 解码后的数据，如果失败返回None
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None


def verify_token(token: str) -> dict:
    """
    验证访问令牌
    
    Args:
        token: JWT Token
        
    Returns:
        dict: 解码后的数据
        
    Raises:
        JWTError: Token验证失败
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload is None:
            raise JWTError("Token解码失败")
        return payload
    except JWTError as e:
        raise JWTError(f"Token验证失败: {str(e)}")
