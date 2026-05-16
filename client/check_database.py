"""
检查本地数据库内容
"""

import sqlite3
from pathlib import Path

# 数据库路径
db_path = Path.home() / ".homework_accompany" / "local.db"

print(f"数据库路径: {db_path}")
print(f"数据库存在: {db_path.exists()}")
print("=" * 60)

if db_path.exists():
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 查询所有会话
    print("\n【学习会话记录】")
    cursor.execute("SELECT * FROM study_sessions ORDER BY id DESC LIMIT 10")
    sessions = cursor.fetchall()
    
    if sessions:
        for session in sessions:
            print(f"\nID: {session['id']}")
            print(f"  本地会话ID: {session['local_session_id']}")
            print(f"  用户ID: {session['user_id']}")
            print(f"  开始时间: {session['start_time']}")
            print(f"  结束时间: {session['end_time']}")
            print(f"  持续时长: {session['duration']}秒")
            print(f"  专注度: {session['focus_score']}")
            print(f"  状态: {session['status']}")
            print(f"  已同步: {session['synced']}")
    else:
        print("  无记录")
    
    # 查询事件
    print("\n" + "=" * 60)
    print("\n【行为事件记录】")
    cursor.execute("SELECT COUNT(*) as count FROM behavior_events")
    event_count = cursor.fetchone()['count']
    print(f"  总数: {event_count}")
    
    if event_count > 0:
        cursor.execute("SELECT * FROM behavior_events ORDER BY id DESC LIMIT 5")
        events = cursor.fetchall()
        for event in events:
            print(f"\n  ID: {event['id']}")
            print(f"    会话ID: {event['session_id']}")
            print(f"    事件类型: {event['event_type']}")
            print(f"    严重程度: {event['severity']}")
            print(f"    时间戳: {event['timestamp']}")
    
    # 查询专注度记录
    print("\n" + "=" * 60)
    print("\n【专注度记录】")
    cursor.execute("SELECT COUNT(*) as count FROM focus_records")
    focus_count = cursor.fetchone()['count']
    print(f"  总数: {focus_count}")
    
    conn.close()
else:
    print("数据库文件不存在！")
