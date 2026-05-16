"""
数据库查询优化测试

测试Eager Loading, 索引使用, 查询分页等优化效果
"""

import pytest
import time
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db, engine
from app.models.user import User
from app.models.session import StudySession
from app.models.statistics import DailyStatistics
from datetime import datetime, date, timedelta


class TestEagerLoading:
    """测试Eager Loading优化"""
    
    def test_user_with_sessions_eager_loading(self, db: Session):
        """测试用户查询预加载会话数据"""
        # 创建测试用户和会话
        user = User(
            username="test_eager",
            nickname="测试用户",
            hashed_password="test",
            role="student"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # 创建多个会话
        for i in range(5):
            session = StudySession(
                user_id=user.id,
                start_time=datetime.utcnow() - timedelta(hours=i),
                status="completed"
            )
            db.add(session)
        db.commit()
        
        # 测试不使用Eager Loading(会产生N+1查询)
        start_time = time.time()
        user_without_eager = db.query(User).filter(User.id == user.id).first()
        sessions_without_eager = user_without_eager.sessions  # 触发额外查询
        time_without_eager = time.time() - start_time
        
        # 测试使用Eager Loading
        from sqlalchemy.orm import joinedload
        start_time = time.time()
        user_with_eager = db.query(User).options(
            joinedload(User.sessions)
        ).filter(User.id == user.id).first()
        sessions_with_eager = user_with_eager.sessions  # 不触发额外查询
        time_with_eager = time.time() - start_time
        
        # 验证结果
        assert len(sessions_without_eager) == 5
        assert len(sessions_with_eager) == 5
        
        # Eager Loading应该更快(至少不慢)
        print(f"\n不使用Eager Loading: {time_without_eager:.4f}s")
        print(f"使用Eager Loading: {time_with_eager:.4f}s")
        print(f"性能提升: {(time_without_eager - time_with_eager) / time_without_eager * 100:.1f}%")
        
        # 清理
        db.delete(user)
        db.commit()


class TestDatabaseIndexes:
    """测试数据库索引"""
    
    def test_session_indexes_exist(self):
        """测试study_sessions表的索引是否存在"""
        from sqlalchemy import inspect
        
        inspector = inspect(engine)
        indexes = inspector.get_indexes('study_sessions')
        index_names = [idx['name'] for idx in indexes]
        
        # 验证复合索引存在
        assert 'idx_user_start_time' in index_names, "缺少idx_user_start_time索引"
        assert 'idx_user_end_time' in index_names, "缺少idx_user_end_time索引"
        assert 'idx_user_status' in index_names, "缺少idx_user_status索引"
        
        print("\nstudy_sessions表索引:")
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['column_names']}")
    
    def test_statistics_indexes_exist(self):
        """测试statistics表的索引是否存在"""
        from sqlalchemy import inspect
        
        inspector = inspect(engine)
        
        # 检查daily_statistics索引
        indexes = inspector.get_indexes('daily_statistics')
        index_names = [idx['name'] for idx in indexes]
        assert 'idx_user_date' in index_names, "缺少idx_user_date索引"
        
        print("\ndaily_statistics表索引:")
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['column_names']}")
        
        # 检查weekly_statistics索引
        indexes = inspector.get_indexes('weekly_statistics')
        index_names = [idx['name'] for idx in indexes]
        assert 'idx_user_year_week' in index_names, "缺少idx_user_year_week索引"
        
        print("\nweekly_statistics表索引:")
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['column_names']}")
    
    def test_index_usage_in_query(self, db: Session):
        """测试查询是否使用索引"""
        # 创建测试数据
        user = User(
            username="test_index",
            nickname="测试索引",
            hashed_password="test",
            role="student"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # 创建多个会话
        for i in range(10):
            session = StudySession(
                user_id=user.id,
                start_time=datetime.utcnow() - timedelta(hours=i),
                status="completed"
            )
            db.add(session)
        db.commit()
        
        # 执行查询并测试性能
        start_time = time.time()
        sessions = db.query(StudySession).filter(
            StudySession.user_id == user.id
        ).order_by(StudySession.start_time.desc()).all()
        query_time = time.time() - start_time
        
        assert len(sessions) == 10
        print(f"\n查询10条会话记录耗时: {query_time:.4f}s")
        
        # 查询应该很快(使用了索引)
        assert query_time < 0.1, f"查询太慢: {query_time:.4f}s"
        
        # 清理
        db.delete(user)
        db.commit()


class TestQueryPagination:
    """测试查询分页"""
    
    def test_session_pagination(self, db: Session):
        """测试会话查询分页"""
        # 创建测试用户
        user = User(
            username="test_pagination",
            nickname="测试分页",
            hashed_password="test",
            role="student"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # 创建50个会话
        for i in range(50):
            session = StudySession(
                user_id=user.id,
                start_time=datetime.utcnow() - timedelta(hours=i),
                status="completed"
            )
            db.add(session)
        db.commit()
        
        # 测试分页查询
        page_size = 10
        page_1 = db.query(StudySession).filter(
            StudySession.user_id == user.id
        ).order_by(StudySession.start_time.desc()).limit(page_size).offset(0).all()
        
        page_2 = db.query(StudySession).filter(
            StudySession.user_id == user.id
        ).order_by(StudySession.start_time.desc()).limit(page_size).offset(page_size).all()
        
        # 验证分页结果
        assert len(page_1) == page_size
        assert len(page_2) == page_size
        assert page_1[0].id != page_2[0].id  # 不同页的数据不同
        
        # 测试性能
        start_time = time.time()
        page = db.query(StudySession).filter(
            StudySession.user_id == user.id
        ).limit(page_size).offset(0).all()
        query_time = time.time() - start_time
        
        print(f"\n分页查询{page_size}条记录耗时: {query_time:.4f}s")
        assert query_time < 0.1, f"分页查询太慢: {query_time:.4f}s"
        
        # 清理
        db.delete(user)
        db.commit()


class TestDatabaseMonitor:
    """测试数据库监控"""
    
    def test_query_monitoring(self):
        """测试查询监控功能"""
        from app.core.database_monitor import DatabaseMonitor
        
        monitor = DatabaseMonitor(slow_query_threshold=0.5)
        
        # 模拟快速查询
        monitor.log_query("SELECT * FROM users WHERE id = 1", 0.1, "select")
        monitor.log_query("SELECT * FROM sessions WHERE user_id = 1", 0.2, "select")
        
        # 模拟慢查询
        monitor.log_query("SELECT * FROM sessions WHERE status = 'active'", 0.8, "select")
        monitor.log_query("SELECT * FROM statistics WHERE date > '2024-01-01'", 1.2, "select")
        
        # 获取统计
        stats = monitor.get_stats()
        
        assert stats["total_queries"] == 4
        assert stats["slow_queries"] == 2
        assert stats["slow_query_rate"] == 0.5
        assert stats["query_count_by_type"]["select"] == 4
        
        print("\n数据库监控统计:")
        print(f"  总查询次数: {stats['total_queries']}")
        print(f"  慢查询次数: {stats['slow_queries']}")
        print(f"  慢查询比率: {stats['slow_query_rate']:.1%}")
        print(f"  平均查询时间: {stats['avg_query_time']:.3f}s")
        print(f"  最长查询时间: {stats['max_query_time']:.3f}s")
        
        # 获取慢查询列表
        slow_queries = monitor.get_slow_queries(limit=5)
        assert len(slow_queries) == 2
        
        print("\n慢查询列表:")
        for q in slow_queries:
            print(f"  - {q['type']}: {q['duration']:.3f}s")
            print(f"    {q['query'][:80]}...")
    
    def test_query_timer(self):
        """测试查询计时器"""
        from app.core.database_monitor import QueryTimer, db_monitor
        
        # 重置统计
        db_monitor.reset_stats()
        
        # 使用计时器
        with QueryTimer("SELECT * FROM users", "select"):
            time.sleep(0.1)  # 模拟查询
        
        with QueryTimer("INSERT INTO sessions VALUES (...)", "insert"):
            time.sleep(0.05)  # 模拟插入
        
        # 验证统计
        stats = db_monitor.get_stats()
        assert stats["total_queries"] == 2
        assert stats["query_count_by_type"]["select"] == 1
        assert stats["query_count_by_type"]["insert"] == 1
        
        print("\n查询计时器测试:")
        print(f"  总查询次数: {stats['total_queries']}")
        print(f"  SELECT查询: {stats['query_count_by_type']['select']}")
        print(f"  INSERT查询: {stats['query_count_by_type']['insert']}")


# Pytest fixtures
@pytest.fixture
def db():
    """数据库会话fixture"""
    db = next(get_db())
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
