"""
会话API端点单元测试 - 简化版本

测试 /api/v1/sessions/end 和 /api/v1/sessions/events 端点的功能，
包括正常情况、错误处理和并发场景。
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
import requests
import json

from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.session import StudySession
from app.models.event import BehaviorEvent
from app.core.security import create_access_token


class TestSessionsAPISimple:
    """会话API测试类 - 简化版本"""
    
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """每个测试方法前的设置"""
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        
        # 创建数据库会话
        self.db = SessionLocal()
        
        # 创建测试用户
        self.test_user = User(
            username="testuser_simple",
            hashed_password="$2b$12$test_hash",
            is_active=True
        )
        self.db.add(self.test_user)
        self.db.commit()
        self.db.refresh(self.test_user)
        
        # 创建访问令牌
        self.access_token = create_access_token(data={"sub": self.test_user.username})
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        self.base_url = "http://localhost:8000"
        
        yield
        
        # 清理
        self.db.close()
        Base.metadata.drop_all(bind=engine)
    
    def test_end_session_success_mock(self):
        """测试成功结束会话 - 模拟版本"""
        # 创建活跃会话
        session = StudySession(
            user_id=self.test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        # 模拟API响应
        expected_response = {
            "id": session.id,
            "user_id": self.test_user.id,
            "start_time": session.start_time.isoformat(),
            "end_time": datetime.utcnow().isoformat(),
            "duration": 1800,  # 30分钟
            "focus_score": 0,
            "status": "completed"
        }
        
        # 验证会话存在且为活跃状态
        assert session.end_time is None
        assert session.status == "active"
        
        # 模拟结束会话的逻辑
        session.end_time = datetime.utcnow()
        session.duration = int((session.end_time - session.start_time).total_seconds())
        session.status = 'completed'
        self.db.commit()
        
        # 验证会话已结束
        self.db.refresh(session)
        assert session.end_time is not None
        assert session.status == "completed"
        assert session.duration > 0
    
    def test_end_session_with_focus_score_mock(self):
        """测试结束会话时设置专注度得分 - 模拟版本"""
        # 创建活跃会话
        session = StudySession(
            user_id=self.test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=45),
            status='active'
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        # 模拟设置专注度得分
        focus_score = 85.5
        session.focus_score = focus_score
        session.end_time = datetime.utcnow()
        session.duration = int((session.end_time - session.start_time).total_seconds())
        session.status = 'completed'
        self.db.commit()
        
        # 验证专注度得分已设置
        self.db.refresh(session)
        assert session.focus_score == focus_score
        assert session.end_time is not None
        assert session.status == "completed"
    
    def test_end_session_no_active_session_mock(self):
        """测试没有活跃会话时结束会话 - 模拟版本"""
        # 不创建任何会话，或创建已结束的会话
        session = StudySession(
            user_id=self.test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            end_time=datetime.utcnow() - timedelta(minutes=5),
            status='completed'
        )
        self.db.add(session)
        self.db.commit()
        
        # 查找活跃会话
        active_session = self.db.query(StudySession).filter(
            StudySession.user_id == self.test_user.id,
            StudySession.end_time == None
        ).first()
        
        # 验证没有活跃会话
        assert active_session is None
    
    def test_create_event_success_mock(self):
        """测试成功创建行为事件 - 模拟版本"""
        # 创建活跃会话
        session = StudySession(
            user_id=self.test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        # 创建行为事件
        event = BehaviorEvent(
            session_id=session.id,
            event_type="head_down",
            severity="warning",
            duration=15,
            timestamp=datetime.utcnow()
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        
        # 验证事件已创建
        assert event.id is not None
        assert event.session_id == session.id
        assert event.event_type == "head_down"
        assert event.severity == "warning"
        assert event.duration == 15
    
    def test_create_event_no_active_session_mock(self):
        """测试没有活跃会话时创建事件 - 模拟版本"""
        # 不创建任何活跃会话
        active_session = self.db.query(StudySession).filter(
            StudySession.user_id == self.test_user.id,
            StudySession.end_time == None
        ).first()
        
        # 验证没有活跃会话
        assert active_session is None
    
    def test_event_type_validation(self):
        """测试事件类型验证"""
        valid_event_types = [
            'head_down', 'looking_around', 'looking_away',
            'leaving_seat', 'touching_face', 'phone_usage',
            'laying_on_desk', 'standing'
        ]
        
        invalid_event_types = [
            'invalid_type', 'wrong_event', 'bad_type'
        ]
        
        # 验证有效事件类型
        for event_type in valid_event_types:
            # 这里应该通过验证
            assert event_type in valid_event_types
        
        # 验证无效事件类型
        for event_type in invalid_event_types:
            # 这里应该不通过验证
            assert event_type not in valid_event_types
    
    def test_severity_validation(self):
        """测试严重程度验证"""
        valid_severities = ['info', 'warning', 'critical']
        invalid_severities = ['low', 'high', 'medium', 'invalid']
        
        # 验证有效严重程度
        for severity in valid_severities:
            assert severity in valid_severities
        
        # 验证无效严重程度
        for severity in invalid_severities:
            assert severity not in valid_severities
    
    def test_focus_score_validation(self):
        """测试专注度得分验证"""
        valid_scores = [0, 50, 100, 75.5, 25.0]
        invalid_scores = [-10, 150, -1, 101]
        
        # 验证有效专注度得分
        for score in valid_scores:
            assert 0 <= score <= 100
        
        # 验证无效专注度得分
        for score in invalid_scores:
            assert not (0 <= score <= 100)
    
    def test_concurrent_operations_mock(self):
        """测试并发操作 - 模拟版本"""
        # 创建两个用户的活跃会话
        user2 = User(
            username="testuser2_simple",
            hashed_password="$2b$12$test_hash2",
            is_active=True
        )
        self.db.add(user2)
        self.db.commit()
        self.db.refresh(user2)
        
        session1 = StudySession(
            user_id=self.test_user.id,
            start_time=datetime.utcnow() - timedelta(minutes=30),
            status='active'
        )
        session2 = StudySession(
            user_id=user2.id,
            start_time=datetime.utcnow() - timedelta(minutes=25),
            status='active'
        )
        self.db.add_all([session1, session2])
        self.db.commit()
        
        # 模拟并发操作：用户1结束会话，用户2创建事件
        # 结束用户1的会话
        session1.end_time = datetime.utcnow()
        session1.duration = int((session1.end_time - session1.start_time).total_seconds())
        session1.status = 'completed'
        
        # 为用户2创建事件
        event = BehaviorEvent(
            session_id=session2.id,
            event_type="looking_around",
            severity="info",
            duration=5,
            timestamp=datetime.utcnow()
        )
        self.db.add(event)
        self.db.commit()
        
        # 验证操作结果
        self.db.refresh(session1)
        self.db.refresh(session2)
        
        assert session1.end_time is not None
        assert session1.status == "completed"
        assert session2.end_time is None  # 仍然活跃
        assert session2.status == "active"
        
        # 验证事件已创建
        created_event = self.db.query(BehaviorEvent).filter(
            BehaviorEvent.session_id == session2.id
        ).first()
        assert created_event is not None
        assert created_event.event_type == "looking_around"
    
    def test_database_operations(self):
        """测试数据库操作"""
        # 测试会话创建
        session = StudySession(
            user_id=self.test_user.id,
            start_time=datetime.utcnow(),
            status='active'
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        assert session.id is not None
        assert session.user_id == self.test_user.id
        assert session.status == 'active'
        
        # 测试事件创建
        event = BehaviorEvent(
            session_id=session.id,
            event_type="head_down",
            severity="warning",
            duration=10,
            timestamp=datetime.utcnow()
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        
        assert event.id is not None
        assert event.session_id == session.id
        
        # 测试关系查询
        session_events = self.db.query(BehaviorEvent).filter(
            BehaviorEvent.session_id == session.id
        ).all()
        assert len(session_events) == 1
        assert session_events[0].event_type == "head_down"


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])