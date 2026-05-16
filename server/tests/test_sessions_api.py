"""
会话API端点单元测试

测试 /api/v1/sessions/end 和 /api/v1/sessions/events 端点的功能，
包括正常情况、错误处理和并发场景。
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch
import httpx

from app.main import app
from app.database import get_db, SessionLocal, engine, Base
from app.models.user import User
from app.models.session import StudySession
from app.models.event import BehaviorEvent
from app.core.security import create_access_token
from app.api.dependencies import get_session_cache
from app.core.cache import SessionCache


@pytest.fixture
def db_session():
    """创建测试数据库会话"""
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


@pytest.fixture
def test_user(db_session):
    """创建测试用户"""
    user = User(
        username="testuser",
        hashed_password="$2b$12$test_hash",
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(test_user):
    """创建认证头"""
    access_token = create_access_token(data={"sub": test_user.username})
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture(autouse=True)
def override_dependencies(db_session):
    """覆盖依赖项"""
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_session_cache] = lambda: AsyncMock(spec=SessionCache)
    
    yield
    
    # 清理
    app.dependency_overrides.clear()


@pytest.fixture
def client():
    """创建测试客户端"""
    with httpx.Client(app=app, base_url="http://testserver") as client:
        yield client


class TestSessionsAPI:
    """会话API测试类"""
    
    def test_end_session_success(self, client, db_session, test_user, auth_headers):
        """测试成功结束会话"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        db_session.refresh(session)
        
        # 调用结束会话API
        response = client.post(
            "/api/v1/sessions/end",
            headers=auth_headers
        )
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == session.id
        assert data["user_id"] == test_user.id
        assert data["status"] == "completed"
        assert data["end_time"] is not None
        assert data["duration"] > 0
        
        # 验证数据库中的会话已结束
        db_session.refresh(session)
        assert session.end_time is not None
        assert session.status == "completed"
        assert session.duration > 0
    
    def test_end_session_with_focus_score(self, db_session, test_user, auth_headers):
        """测试结束会话时设置专注度得分"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=45),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        db_session.refresh(session)
        
        # 调用结束会话API，传递专注度得分
        focus_score = 85.5
        response = client.post(
            "/api/v1/sessions/end",
            json={"focus_score": focus_score},
            headers=auth_headers
        )
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert data["focus_score"] == focus_score
        
        # 验证数据库中的专注度得分已更新
        db_session.refresh(session)
        assert session.focus_score == focus_score
    
    def test_end_session_no_active_session(self, db_session, test_user, auth_headers):
        """测试没有活跃会话时结束会话"""
        # 不创建任何会话
        
        # 调用结束会话API
        response = client.post(
            "/api/v1/sessions/end",
            headers=auth_headers
        )
        
        # 验证返回404错误
        assert response.status_code == 404
        assert "没有进行中的学习会话" in response.json()["detail"]
    
    def test_end_session_invalid_focus_score(self, db_session, test_user, auth_headers):
        """测试无效的专注度得分"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试超出范围的专注度得分
        invalid_scores = [-10, 150, "invalid"]
        
        for score in invalid_scores:
            response = client.post(
                "/api/v1/sessions/end",
                json={"focus_score": score},
                headers=auth_headers
            )
            
            # 验证返回422验证错误
            assert response.status_code == 422
    
    def test_end_session_unauthorized(self, db_session, test_user):
        """测试未授权访问"""
        # 不提供认证头
        response = client.post("/api/v1/sessions/end")
        
        # 验证返回401错误
        assert response.status_code == 401
    
    def test_create_event_success(self, db_session, test_user, auth_headers):
        """测试成功创建行为事件"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        db_session.refresh(session)
        
        # 调用创建事件API
        event_data = {
            "event_type": "head_down",
            "severity": "warning",
            "duration": 15,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=auth_headers
        )
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["session_id"] == session.id
        assert data["event_type"] == event_data["event_type"]
        assert data["severity"] == event_data["severity"]
        assert "event_id" in data
        
        # 验证数据库中的事件已创建
        event = db_session.query(BehaviorEvent).filter(
            BehaviorEvent.id == data["event_id"]
        ).first()
        assert event is not None
        assert event.session_id == session.id
        assert event.event_type == event_data["event_type"]
        assert event.severity == event_data["severity"]
        assert event.duration == event_data["duration"]
    
    def test_create_event_no_active_session(self, db_session, test_user, auth_headers):
        """测试没有活跃会话时创建事件"""
        # 不创建任何会话
        
        # 调用创建事件API
        event_data = {
            "event_type": "head_down",
            "severity": "warning",
            "duration": 15,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=auth_headers
        )
        
        # 验证返回404错误
        assert response.status_code == 404
        assert "没有活跃的学习会话" in response.json()["detail"]
    
    def test_create_event_invalid_event_type(self, db_session, test_user, auth_headers):
        """测试无效的事件类型"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试无效的事件类型
        event_data = {
            "event_type": "invalid_type",
            "severity": "warning",
            "duration": 15,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=auth_headers
        )
        
        # 验证返回422验证错误
        assert response.status_code == 422
    
    def test_create_event_invalid_severity(self, db_session, test_user, auth_headers):
        """测试无效的严重程度"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试无效的严重程度
        event_data = {
            "event_type": "head_down",
            "severity": "invalid_severity",
            "duration": 15,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=auth_headers
        )
        
        # 验证返回422验证错误
        assert response.status_code == 422
    
    def test_create_event_invalid_timestamp(self, db_session, test_user, auth_headers):
        """测试无效的时间戳格式"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试无效的时间戳格式
        event_data = {
            "event_type": "head_down",
            "severity": "warning",
            "duration": 15,
            "timestamp": "invalid_timestamp"
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=auth_headers
        )
        
        # 验证返回422验证错误
        assert response.status_code == 422
    
    def test_create_event_negative_duration(self, db_session, test_user, auth_headers):
        """测试负数持续时间"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试负数持续时间
        event_data = {
            "event_type": "head_down",
            "severity": "warning",
            "duration": -5,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=auth_headers
        )
        
        # 验证返回422验证错误
        assert response.status_code == 422
    
    def test_create_event_unauthorized(self, db_session, test_user):
        """测试未授权访问创建事件"""
        # 不提供认证头
        event_data = {
            "event_type": "head_down",
            "severity": "warning",
            "duration": 15,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        response = client.post(
            "/api/v1/sessions/events",
            json=event_data
        )
        
        # 验证返回401错误
        assert response.status_code == 401
    
    def test_concurrent_end_session(self, db_session, test_user, auth_headers):
        """测试并发结束会话场景"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        db_session.refresh(session)
        
        # 模拟并发请求
        def end_session_request():
            return client.post(
                "/api/v1/sessions/end",
                headers=auth_headers
            )
        
        # 第一个请求应该成功
        response1 = end_session_request()
        assert response1.status_code == 200
        
        # 第二个请求应该失败（没有活跃会话）
        response2 = end_session_request()
        assert response2.status_code == 404
        assert "没有进行中的学习会话" in response2.json()["detail"]
    
    def test_concurrent_create_events(self, db_session, test_user, auth_headers):
        """测试并发创建事件场景"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        db_session.refresh(session)
        
        # 创建多个事件数据
        event_data_list = [
            {
                "event_type": "head_down",
                "severity": "warning",
                "duration": 10,
                "timestamp": (datetime.utcnow() - timedelta(seconds=i)).isoformat()
            }
            for i in range(5)
        ]
        
        # 并发创建事件
        responses = []
        for event_data in event_data_list:
            response = client.post(
                "/api/v1/sessions/events",
                json=event_data,
                headers=auth_headers
            )
            responses.append(response)
        
        # 验证所有请求都成功
        for response in responses:
            assert response.status_code == 200
            assert response.json()["status"] == "success"
        
        # 验证数据库中创建了所有事件
        events = db_session.query(BehaviorEvent).filter(
            BehaviorEvent.session_id == session.id
        ).all()
        assert len(events) == len(event_data_list)
    
    def test_multiple_users_concurrent_operations(self, db_session, test_user, auth_headers):
        """测试多个用户并发操作"""
        # 创建第二个测试用户
        user2 = User(
            username="testuser2",
            hashed_password="$2b$12$test_hash2",
            is_active=True
        )
        db_session.add(user2)
        db_session.commit()
        db_session.refresh(user2)
        
        # 为两个用户创建活跃会话
        session1 = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        session2 = StudySession(
            user_id=user2.id,
            start_time=datetime.utcnow() - timedelta(minutes=25),
            status='active'
        )
        db_session.add_all([session1, session2])
        db_session.commit()
        
        # 创建第二个用户的访问令牌
        access_token2 = create_access_token(data={"sub": user2.username})
        headers2 = {"Authorization": f"Bearer {access_token2}"}
        
        # 并发操作：用户1结束会话，用户2创建事件
        response1 = client.post(
            "/api/v1/sessions/end",
            headers=auth_headers
        )
        
        event_data = {
            "event_type": "looking_around",
            "severity": "info",
            "duration": 5,
            "timestamp": datetime.utcnow().isoformat()
        }
        response2 = client.post(
            "/api/v1/sessions/events",
            json=event_data,
            headers=headers2
        )
        
        # 验证两个操作都成功
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        # 验证用户1的会话已结束
        db_session.refresh(session1)
        assert session1.end_time is not None
        assert session1.status == "completed"
        
        # 验证用户2的事件已创建
        event = db_session.query(BehaviorEvent).filter(
            BehaviorEvent.session_id == session2.id
        ).first()
        assert event is not None
        assert event.event_type == event_data["event_type"]
    
    def test_database_rollback_on_error(self, db_session, test_user, auth_headers):
        """测试数据库错误时的回滚"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 模拟数据库错误
        with patch.object(db_session, 'commit', side_effect=Exception("Database error")):
            response = client.post(
                "/api/v1/sessions/end",
                headers=auth_headers
            )
            
            # 验证返回500错误
            assert response.status_code == 500
            assert "结束学习会话失败" in response.json()["detail"]
        
        # 验证会话状态没有改变（回滚成功）
        db_session.refresh(session)
        assert session.end_time is None
        assert session.status == "active"
    
    def test_valid_event_types(self, db_session, test_user, auth_headers):
        """测试所有有效的事件类型"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试所有有效的事件类型
        valid_event_types = [
            'head_down', 'looking_around', 'looking_away',
            'leaving_seat', 'touching_face', 'phone_usage',
            'laying_on_desk', 'standing'
        ]
        
        for event_type in valid_event_types:
            event_data = {
                "event_type": event_type,
                "severity": "warning",
                "duration": 10,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            response = client.post(
                "/api/v1/sessions/events",
                json=event_data,
                headers=auth_headers
            )
            
            # 验证所有有效事件类型都能成功创建
            assert response.status_code == 200, f"Event type {event_type} failed"
            assert response.json()["event_type"] == event_type
    
    def test_valid_severity_levels(self, db_session, test_user, auth_headers):
        """测试所有有效的严重程度"""
        # 创建活跃会话
        session = StudySession(
            user_id=test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        db_session.add(session)
        db_session.commit()
        
        # 测试所有有效的严重程度
        valid_severities = ['info', 'warning', 'critical']
        
        for severity in valid_severities:
            event_data = {
                "event_type": "head_down",
                "severity": severity,
                "duration": 10,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            response = client.post(
                "/api/v1/sessions/events",
                json=event_data,
                headers=auth_headers
            )
            
            # 验证所有有效严重程度都能成功创建
            assert response.status_code == 200, f"Severity {severity} failed"
            assert response.json()["severity"] == severity


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])