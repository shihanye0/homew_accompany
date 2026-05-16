"""测试登录功能"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine
from app.models.user import User
from app.core.security import verify_password
from app.config import settings

print("=== 数据库配置检查 ===")
print(f"DATABASE_URL: {settings.DATABASE_URL}")
print(f"数据库引擎: {engine.url}")
print()

print("=== 测试数据库连接 ===")
try:
    db = SessionLocal()
    
    # 查询用户
    users = db.query(User).all()
    print(f"找到 {len(users)} 个用户:")
    for user in users:
        print(f"  - ID: {user.id}, 用户名: {user.username}, 手机: {user.phone}")
    
    # 测试登录
    print("\n=== 测试登录验证 ===")
    test_user = db.query(User).filter(User.username == "user1").first()
    if test_user:
        print(f"找到用户: {test_user.username}")
        print(f"密码哈希: {test_user.hashed_password[:50]}...")
        
        # 测试密码验证
        is_valid = verify_password("password123", test_user.hashed_password)
        print(f"密码验证结果: {'✓ 成功' if is_valid else '✗ 失败'}")
    else:
        print("未找到测试用户 user1")
    
    db.close()
    print("\n✅ 数据库连接正常")
    
except Exception as e:
    print(f"\n✗ 数据库连接失败: {e}")
    import traceback
    traceback.print_exc()
