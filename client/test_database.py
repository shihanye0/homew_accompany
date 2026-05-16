"""
测试本地数据库功能
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data.local_db import DatabaseManager
from data.session_manager import SessionManager
from datetime import datetime
import time

def test_database():
    """测试数据库功能"""
    print("=" * 50)
    print("测试本地数据库功能")
    print("=" * 50)
    
    # 创建数据库管理器
    db = DatabaseManager()
    print(f"✓ 数据库路径: {db.db_path}")
    
    # 创建会话管理器
    session_mgr = SessionManager(user_id=1, db_manager=db)
    print("✓ 会话管理器创建成功")
    
    # 开始会话
    local_session_id = session_mgr.start_session()
    print(f"✓ 会话已开始: {local_session_id}")
    print(f"  - session_id: {session_mgr.current_session_id}")
    
    # 模拟学习5秒
    print("\n模拟学习5秒...")
    time.sleep(5)
    
    # 记录一些事件
    session_mgr.record_event('head_down', 'medium', 3)
    print("✓ 记录事件: head_down")
    
    session_mgr.record_focus(85.5)
    print("✓ 记录专注度: 85.5")
    
    # 结束会话
    stats = session_mgr.end_session(focus_score=85.5)
    print(f"\n✓ 会话已结束:")
    print(f"  - session_id: {stats['session_id']}")
    print(f"  - duration: {stats['duration']}秒")
    print(f"  - focus_score: {stats['focus_score']}")
    
    # 验证数据库
    print("\n" + "=" * 50)
    print("验证数据库记录")
    print("=" * 50)
    
    cursor = db.conn.cursor()
    
    # 查询会话
    cursor.execute("SELECT * FROM study_sessions WHERE id = ?", (stats['session_id'],))
    session = cursor.fetchone()
    if session:
        print("✓ 会话记录存在:")
        print(f"  - id: {session['id']}")
        print(f"  - local_session_id: {session['local_session_id']}")
        print(f"  - user_id: {session['user_id']}")
        print(f"  - duration: {session['duration']}")
        print(f"  - focus_score: {session['focus_score']}")
        print(f"  - status: {session['status']}")
        print(f"  - synced: {session['synced']}")
    else:
        print("✗ 会话记录不存在！")
    
    # 查询事件
    cursor.execute("SELECT * FROM behavior_events WHERE session_id = ?", (stats['session_id'],))
    events = cursor.fetchall()
    print(f"\n✓ 事件记录数量: {len(events)}")
    for event in events:
        print(f"  - {event['event_type']} ({event['severity']})")
    
    # 查询专注度记录
    cursor.execute("SELECT * FROM focus_records WHERE session_id = ?", (stats['session_id'],))
    focus_records = cursor.fetchall()
    print(f"\n✓ 专注度记录数量: {len(focus_records)}")
    for record in focus_records:
        print(f"  - {record['focus_score']}")
    
    # 获取今日统计
    today_stats = session_mgr.get_today_stats()
    print(f"\n✓ 今日统计:")
    print(f"  - 学习时长: {today_stats['total_duration']}秒")
    print(f"  - 平均专注度: {today_stats['avg_focus']:.2f}")
    print(f"  - 异常次数: {today_stats['alert_count']}")
    
    # 关闭
    session_mgr.close()
    print("\n✓ 测试完成")

if __name__ == "__main__":
    test_database()
