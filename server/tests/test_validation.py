"""
验证模型单元测试

测试所有Pydantic验证模型的验证规则
"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError
from app.schemas.validation import (
    MessageCreate, MessageType,
    FocusScoreUpdate,
    PostureUpdate, PostureType,
    SessionCreate
)


class TestMessageCreate:
    """测试MessageCreate验证模型"""
    
    def test_valid_message(self):
        """测试有效的消息"""
        message = MessageCreate(
            from_user_id=1,
            to_user_id=2,
            content="你好",
            message_type=MessageType.TEXT
        )
        assert message.from_user_id == 1
        assert message.to_user_id == 2
        assert message.content == "你好"
        assert message.message_type == MessageType.TEXT
    
    def test_content_strip_whitespace(self):
        """测试内容自动去除空白"""
        message = MessageCreate(
            from_user_id=1,
            to_user_id=2,
            content="  你好  "
        )
        assert message.content == "你好"
    
    def test_empty_content_fails(self):
        """测试空内容验证失败"""
        with pytest.raises(ValidationError) as exc_info:
            MessageCreate(
                from_user_id=1,
                to_user_id=2,
                content="   "
            )
        assert "消息内容不能为空" in str(exc_info.value)
    
    def test_invalid_user_id(self):
        """测试无效的用户ID"""
        with pytest.raises(ValidationError):
            MessageCreate(
                from_user_id=0,
                to_user_id=2,
                content="你好"
            )
        
        with pytest.raises(ValidationError):
            MessageCreate(
                from_user_id=-1,
                to_user_id=2,
                content="你好"
            )
    
    def test_content_too_long(self):
        """测试内容过长"""
        with pytest.raises(ValidationError):
            MessageCreate(
                from_user_id=1,
                to_user_id=2,
                content="a" * 1001
            )
    
    def test_invalid_message_type(self):
        """测试无效的消息类型"""
        with pytest.raises(ValidationError):
            MessageCreate(
                from_user_id=1,
                to_user_id=2,
                content="你好",
                message_type="invalid_type"
            )
    
    def test_default_message_type(self):
        """测试默认消息类型"""
        message = MessageCreate(
            from_user_id=1,
            to_user_id=2,
            content="你好"
        )
        assert message.message_type == MessageType.TEXT


class TestFocusScoreUpdate:
    """测试FocusScoreUpdate验证模型"""
    
    def test_valid_focus_score(self):
        """测试有效的专注度"""
        update = FocusScoreUpdate(
            user_id=1,
            focus_score=85.5,
            session_id=123
        )
        assert update.user_id == 1
        assert update.focus_score == 85.5
        assert update.session_id == 123
    
    def test_score_rounding(self):
        """测试分数四舍五入"""
        update = FocusScoreUpdate(
            user_id=1,
            focus_score=85.567
        )
        assert update.focus_score == 85.57
    
    def test_score_out_of_range(self):
        """测试分数超出范围"""
        with pytest.raises(ValidationError):
            FocusScoreUpdate(
                user_id=1,
                focus_score=-1
            )
        
        with pytest.raises(ValidationError):
            FocusScoreUpdate(
                user_id=1,
                focus_score=101
            )
    
    def test_boundary_values(self):
        """测试边界值"""
        # 最小值
        update_min = FocusScoreUpdate(
            user_id=1,
            focus_score=0
        )
        assert update_min.focus_score == 0
        
        # 最大值
        update_max = FocusScoreUpdate(
            user_id=1,
            focus_score=100
        )
        assert update_max.focus_score == 100
    
    def test_optional_session_id(self):
        """测试可选的会话ID"""
        update = FocusScoreUpdate(
            user_id=1,
            focus_score=85.5
        )
        assert update.session_id is None
    
    def test_timestamp_default(self):
        """测试时间戳默认值"""
        update = FocusScoreUpdate(
            user_id=1,
            focus_score=85.5
        )
        assert isinstance(update.timestamp, datetime)
        assert update.timestamp <= datetime.now()


class TestPostureUpdate:
    """测试PostureUpdate验证模型"""
    
    def test_valid_posture(self):
        """测试有效的姿态"""
        update = PostureUpdate(
            user_id=1,
            posture_type=PostureType.NORMAL,
            confidence=0.95,
            session_id=123
        )
        assert update.user_id == 1
        assert update.posture_type == PostureType.NORMAL
        assert update.confidence == 0.95
        assert update.session_id == 123
    
    def test_confidence_rounding(self):
        """测试置信度四舍五入"""
        update = PostureUpdate(
            user_id=1,
            posture_type=PostureType.NORMAL,
            confidence=0.9567
        )
        assert update.confidence == 0.957
    
    def test_confidence_out_of_range(self):
        """测试置信度超出范围"""
        with pytest.raises(ValidationError):
            PostureUpdate(
                user_id=1,
                posture_type=PostureType.NORMAL,
                confidence=-0.1
            )
        
        with pytest.raises(ValidationError):
            PostureUpdate(
                user_id=1,
                posture_type=PostureType.NORMAL,
                confidence=1.1
            )
    
    def test_all_posture_types(self):
        """测试所有姿态类型"""
        posture_types = [
            PostureType.NORMAL,
            PostureType.HEAD_DOWN,
            PostureType.LAYING,
            PostureType.LOOKING_AWAY,
            PostureType.STANDING
        ]
        
        for posture_type in posture_types:
            update = PostureUpdate(
                user_id=1,
                posture_type=posture_type,
                confidence=0.9
            )
            assert update.posture_type == posture_type
    
    def test_invalid_posture_type(self):
        """测试无效的姿态类型"""
        with pytest.raises(ValidationError):
            PostureUpdate(
                user_id=1,
                posture_type="invalid_posture",
                confidence=0.9
            )


class TestSessionCreate:
    """测试SessionCreate验证模型"""
    
    def test_valid_session(self):
        """测试有效的会话"""
        start_time = datetime.now() - timedelta(minutes=5)
        session = SessionCreate(
            user_id=1,
            start_time=start_time,
            device_info={"os": "Windows", "version": "10"},
            local_session_id="session_123"
        )
        assert session.user_id == 1
        assert session.start_time == start_time
        assert session.device_info == {"os": "Windows", "version": "10"}
        assert session.local_session_id == "session_123"
    
    def test_future_start_time_fails(self):
        """测试未来时间验证失败"""
        future_time = datetime.now() + timedelta(hours=1)
        with pytest.raises(ValidationError) as exc_info:
            SessionCreate(
                user_id=1,
                start_time=future_time
            )
        assert "开始时间不能是未来时间" in str(exc_info.value)
    
    def test_optional_fields(self):
        """测试可选字段"""
        session = SessionCreate(
            user_id=1,
            start_time=datetime.now()
        )
        assert session.device_info is None
        assert session.local_session_id is None
    
    def test_local_session_id_too_long(self):
        """测试本地会话ID过长"""
        with pytest.raises(ValidationError):
            SessionCreate(
                user_id=1,
                start_time=datetime.now(),
                local_session_id="a" * 101
            )
    
    def test_device_info_dict(self):
        """测试设备信息字典"""
        device_info = {
            "os": "Windows",
            "version": "10",
            "python_version": "3.8",
            "hostname": "test-pc"
        }
        session = SessionCreate(
            user_id=1,
            start_time=datetime.now(),
            device_info=device_info
        )
        assert session.device_info == device_info


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
