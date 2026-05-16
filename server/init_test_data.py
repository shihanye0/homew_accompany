"""
初始化测试数据
"""

import sys
import os
from datetime import datetime, timedelta
import random

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from app.models import User, StudySession, BehaviorEvent
from app.core.security import get_password_hash


def init_test_data():
    """初始化测试数据"""
    db = SessionLocal()
    
    try:
        # 1. 创建测试用户
        print("1. 创建测试用户...")
        user = db.query(User).filter(User.username == "user1").first()
        if not user:
            user = User(
                username="user1",
                nickname="测试用户",
                phone="13800138000",
                hashed_password=get_password_hash("password123")
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"✓ 创建用户: {user.username} (ID: {user.id})")
        else:
            print(f"✓ 用户已存在: {user.username} (ID: {user.id})")
        
        # 2. 创建测试学习会话（最近7天）
        print("\n2. 创建测试学习会话...")
        session_count = 0
        event_count = 0
        
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            
            # 每天创建2-3个会话
            daily_sessions = random.randint(2, 3)
            for j in range(daily_sessions):
                start_time = date.replace(
                    hour=random.randint(14, 20),
                    minute=random.randint(0, 59),
                    second=0
                )
                duration = random.randint(1800, 5400)  # 30分钟到90分钟
                focus_score = random.uniform(60, 95)
                
                session = StudySession(
                    user_id=user.id,
                    local_session_id=f"test-session-{i}-{j}",
                    start_time=start_time,
                    end_time=start_time + timedelta(seconds=duration),
                    duration=duration,
                    focus_score=focus_score,
                    status="completed"
                )
                db.add(session)
                db.flush()  # 获取session.id
                session_count += 1
                
                # 为每个会话创建一些事件
                events_per_session = random.randint(3, 8)
                for k in range(events_per_session):
                    event_time = start_time + timedelta(seconds=random.randint(0, duration))
                    event_types = ['head_down', 'laying', 'look_around', 'leave_seat']
                    event_type = random.choice(event_types)
                    
                    event = BehaviorEvent(
                        session_id=session.id,
                        event_type=event_type,
                        severity='medium',
                        duration=random.randint(5, 30),
                        timestamp=event_time
                    )
                    db.add(event)
                    event_count += 1
        
        db.commit()
        print(f"✓ 创建了 {session_count} 个学习会话")
        print(f"✓ 创建了 {event_count} 个行为事件")
        
        # 3. 统计数据
        total_sessions = db.query(StudySession).filter(
            StudySession.user_id == user.id
        ).count()
        total_events = db.query(BehaviorEvent).count()
        
        print(f"\n数据统计:")
        print(f"  用户数: 1")
        print(f"  学习会话: {total_sessions}")
        print(f"  行为事件: {total_events}")
        
        print("\n✅ 测试数据初始化完成！")
        
    except Exception as e:
        print(f"✗ 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_test_data()
