"""
第二阶段功能测试脚本
测试核心检测功能和本地数据库
"""

import sys
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from data.local_db import DatabaseManager
from data.session_manager import SessionManager
from datetime import datetime


def test_database():
    """测试数据库功能"""
    print("=" * 50)
    print("测试本地数据库功能")
    print("=" * 50)
    
    # 创建数据库管理器
    db = DatabaseManager(db_path="test_local.db")
    print("✅ 数据库初始化成功")
    
    # 创建会话
    session_id = db.create_session(
        local_session_id="test-uuid-123",
        user_id=1,
        start_time=datetime.now()
    )
    print(f"✅ 创建会话成功，ID: {session_id}")
    
    # 添加事件
    db.add_event(
        session_id=session_id,
        event_type="head_down",
        severity="medium",
        duration=5,
        timestamp=datetime.now(),
        metadata={"test": "data"}
    )
    print("✅ 添加事件成功")
    
    # 添加专注度记录
    db.add_focus_record(
        session_id=session_id,
        focus_score=85.5,
        timestamp=datetime.now()
    )
    print("✅ 添加专注度记录成功")
    
    # 更新会话
    db.update_session(
        session_id=session_id,
        end_time=datetime.now(),
        duration=300,
        focus_score=85.5,
        status="completed"
    )
    print("✅ 更新会话成功")
    
    # 查询未同步数据
    unsynced = db.get_unsynced_sessions()
    print(f"✅ 查询未同步会话: {len(unsynced)} 条")
    
    # 获取今日统计
    stats = db.get_today_stats(user_id=1)
    print(f"✅ 今日统计: {stats}")
    
    # 清理
    db.close()
    print("✅ 数据库关闭成功")
    
    # 删除测试数据库
    import os
    if os.path.exists("test_local.db"):
        os.remove("test_local.db")
        print("✅ 测试数据库已清理")


def test_session_manager():
    """测试会话管理器"""
    print("\n" + "=" * 50)
    print("测试会话管理器功能")
    print("=" * 50)
    
    # 创建会话管理器
    manager = SessionManager(user_id=1, db_manager=DatabaseManager(db_path="test_session.db"))
    print("✅ 会话管理器初始化成功")
    
    # 开始会话
    session_id = manager.start_session()
    print(f"✅ 开始会话成功，UUID: {session_id}")
    
    # 记录事件
    manager.record_event(
        event_type="head_down",
        severity="medium",
        duration=5
    )
    print("✅ 记录事件成功")
    
    # 记录专注度
    manager.record_focus(focus_score=88.0)
    print("✅ 记录专注度成功")
    
    # 结束会话
    stats = manager.end_session(focus_score=88.0)
    print(f"✅ 结束会话成功: {stats}")
    
    # 获取今日统计
    today_stats = manager.get_today_stats()
    print(f"✅ 今日统计: {today_stats}")
    
    # 清理
    manager.close()
    print("✅ 会话管理器关闭成功")
    
    # 删除测试数据库
    import os
    if os.path.exists("test_session.db"):
        os.remove("test_session.db")
        print("✅ 测试数据库已清理")


def test_imports():
    """测试所有模块导入"""
    print("\n" + "=" * 50)
    print("测试模块导入")
    print("=" * 50)
    
    try:
        from core.pose_detector import PoseDetector
        print("✅ pose_detector 导入成功")
    except Exception as e:
        print(f"❌ pose_detector 导入失败: {e}")
    
    try:
        from core.focus_analyzer import FocusAnalyzer
        print("✅ focus_analyzer 导入成功")
    except Exception as e:
        print(f"❌ focus_analyzer 导入失败: {e}")
    
    try:
        from utils.camera import CameraManager
        print("✅ camera 导入成功")
    except Exception as e:
        print(f"❌ camera 导入失败: {e}")
    
    try:
        from utils.config import Config
        print("✅ config 导入成功")
    except Exception as e:
        print(f"❌ config 导入失败: {e}")
    
    try:
        from utils.drawing import DrawingUtils
        print("✅ drawing 导入成功")
    except Exception as e:
        print(f"❌ drawing 导入失败: {e}")
    
    try:
        from api.http_client import APIClient
        print("✅ http_client 导入成功")
    except Exception as e:
        print(f"❌ http_client 导入失败: {e}")


if __name__ == "__main__":
    print("\n🚀 开始第二阶段功能测试\n")
    
    # 测试导入
    test_imports()
    
    # 测试数据库
    test_database()
    
    # 测试会话管理器
    test_session_manager()
    
    print("\n" + "=" * 50)
    print("✅ 所有测试完成！")
    print("=" * 50)
