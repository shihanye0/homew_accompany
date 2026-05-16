"""
权限检查器测试

测试PermissionChecker类的所有权限验证功能
"""

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.permissions import PermissionChecker
from app.models.user import User
from app.models.parent_child import ParentChild
from app.models.message import Message


class TestPermissionChecker:
    """权限检查器测试类"""
    
    def test_check_user_access_self(self, db_session: Session):
        """测试用户访问自己的数据"""
        checker = PermissionChecker(db_session)
        
        # 用户访问自己的数据应该成功
        assert checker.check_user_access(1, 1) == True
    
    def test_check_user_access_other(self, db_session: Session):
        """测试用户访问其他用户的数据"""
        checker = PermissionChecker(db_session)
        
        # 用户访问其他用户的数据应该失败
        with pytest.raises(HTTPException) as exc_info:
            checker.check_user_access(1, 2)
        
        assert exc_info.value.status_code == 403
        assert "无权访问其他用户的数据" in exc_info.value.detail
    
    def test_check_parent_access_valid(self, db_session: Session):
        """测试家长访问孩子数据(有效绑定)"""
        # 创建家长和孩子用户
        parent = User(username="parent", hashed_password="hash")
        child = User(username="child", hashed_password="hash")
        db_session.add(parent)
        db_session.add(child)
        db_session.commit()
        
        # 创建绑定关系
        binding = ParentChild(parent_id=parent.id, child_id=child.id)
        db_session.add(binding)
        db_session.commit()
        
        checker = PermissionChecker(db_session)
        
        # 家长访问孩子数据应该成功
        assert checker.check_parent_access(parent.id, child.id) == True
    
    def test_check_parent_access_invalid(self, db_session: Session):
        """测试家长访问孩子数据(无效绑定)"""
        # 创建家长和孩子用户
        parent = User(username="parent2", hashed_password="hash")
        child = User(username="child2", hashed_password="hash")
        db_session.add(parent)
        db_session.add(child)
        db_session.commit()
        
        # 不创建绑定关系
        
        checker = PermissionChecker(db_session)
        
        # 家长访问未绑定的孩子数据应该失败
        with pytest.raises(HTTPException) as exc_info:
            checker.check_parent_access(parent.id, child.id)
        
        assert exc_info.value.status_code == 403
        assert "无权访问该孩子的数据" in exc_info.value.detail
    
    def test_check_message_access_sender(self, db_session: Session):
        """测试消息发送者访问消息"""
        # 创建用户
        user1 = User(username="user1", hashed_password="hash")
        user2 = User(username="user2", hashed_password="hash")
        db_session.add(user1)
        db_session.add(user2)
        db_session.commit()
        
        # 创建消息
        message = Message(
            from_user_id=user1.id,
            to_user_id=user2.id,
            content="测试消息",
            message_type="text"
        )
        db_session.add(message)
        db_session.commit()
        
        checker = PermissionChecker(db_session)
        
        # 发送者访问消息应该成功
        assert checker.check_message_access(user1.id, message.id) == True
    
    def test_check_message_access_receiver(self, db_session: Session):
        """测试消息接收者访问消息"""
        # 创建用户
        user1 = User(username="user3", hashed_password="hash")
        user2 = User(username="user4", hashed_password="hash")
        db_session.add(user1)
        db_session.add(user2)
        db_session.commit()
        
        # 创建消息
        message = Message(
            from_user_id=user1.id,
            to_user_id=user2.id,
            content="测试消息",
            message_type="text"
        )
        db_session.add(message)
        db_session.commit()
        
        checker = PermissionChecker(db_session)
        
        # 接收者访问消息应该成功
        assert checker.check_message_access(user2.id, message.id) == True
    
    def test_check_message_access_other(self, db_session: Session):
        """测试其他用户访问消息"""
        # 创建用户
        user1 = User(username="user5", hashed_password="hash")
        user2 = User(username="user6", hashed_password="hash")
        user3 = User(username="user7", hashed_password="hash")
        db_session.add(user1)
        db_session.add(user2)
        db_session.add(user3)
        db_session.commit()
        
        # 创建消息
        message = Message(
            from_user_id=user1.id,
            to_user_id=user2.id,
            content="测试消息",
            message_type="text"
        )
        db_session.add(message)
        db_session.commit()
        
        checker = PermissionChecker(db_session)
        
        # 其他用户访问消息应该失败
        with pytest.raises(HTTPException) as exc_info:
            checker.check_message_access(user3.id, message.id)
        
        assert exc_info.value.status_code == 403
        assert "无权访问该消息" in exc_info.value.detail
    
    def test_check_message_access_not_found(self, db_session: Session):
        """测试访问不存在的消息"""
        checker = PermissionChecker(db_session)
        
        # 访问不存在的消息应该返回404
        with pytest.raises(HTTPException) as exc_info:
            checker.check_message_access(1, 99999)
        
        assert exc_info.value.status_code == 404
        assert "消息不存在" in exc_info.value.detail
    
    def test_check_self_or_parent_self(self, db_session: Session):
        """测试本人访问自己的数据"""
        checker = PermissionChecker(db_session)
        
        # 本人访问自己的数据应该成功
        assert checker.check_self_or_parent(1, 1) == True
    
    def test_check_self_or_parent_parent(self, db_session: Session):
        """测试家长访问孩子数据"""
        # 创建家长和孩子用户
        parent = User(username="parent3", hashed_password="hash")
        child = User(username="child3", hashed_password="hash")
        db_session.add(parent)
        db_session.add(child)
        db_session.commit()
        
        # 创建绑定关系
        binding = ParentChild(parent_id=parent.id, child_id=child.id)
        db_session.add(binding)
        db_session.commit()
        
        checker = PermissionChecker(db_session)
        
        # 家长访问孩子数据应该成功
        assert checker.check_self_or_parent(parent.id, child.id) == True
    
    def test_check_self_or_parent_other(self, db_session: Session):
        """测试其他用户访问数据"""
        # 创建用户
        user1 = User(username="user8", hashed_password="hash")
        user2 = User(username="user9", hashed_password="hash")
        db_session.add(user1)
        db_session.add(user2)
        db_session.commit()
        
        checker = PermissionChecker(db_session)
        
        # 其他用户访问数据应该失败
        with pytest.raises(HTTPException) as exc_info:
            checker.check_self_or_parent(user1.id, user2.id)
        
        assert exc_info.value.status_code == 403
        assert "无权访问该用户的数据" in exc_info.value.detail


# Pytest fixtures
@pytest.fixture
def db_session():
    """创建测试数据库会话"""
    from app.database import SessionLocal, engine, Base
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    # 创建会话
    db = SessionLocal()
    
    try:
        yield db
    finally:
        # 清理
        db.rollback()
        db.close()
        
        # 删除所有表
        Base.metadata.drop_all(bind=engine)


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
