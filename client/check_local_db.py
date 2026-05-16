"""
检查本地数据库
"""

import sqlite3
from pathlib import Path

db_path = Path.home() / ".homework_accompany" / "local.db"

if not db_path.exists():
    print(f"✗ 本地数据库不存在: {db_path}")
    exit(1)

print(f"✓ 本地数据库位置: {db_path}")
print(f"✓ 文件大小: {db_path.stat().st_size} 字节")

conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

# 检查表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"\n数据库表: {len(tables)}个")
for table in tables:
    print(f"  - {table[0]}")

# 检查study_sessions表
cursor.execute("SELECT COUNT(*) FROM study_sessions")
session_count = cursor.fetchone()[0]
print(f"\nstudy_sessions表: {session_count}条记录")

if session_count > 0:
    cursor.execute("""
        SELECT id, local_session_id, user_id, start_time, end_time, 
               duration, focus_score, status, synced
        FROM study_sessions
        ORDER BY id DESC
        LIMIT 5
    """)
    sessions = cursor.fetchall()
    print("\n最新的5条会话记录:")
    for session in sessions:
        print(f"  ID={session[0]}, local_id={session[1][:8]}..., "
              f"user_id={session[2]}, duration={session[5]}, "
              f"focus={session[6]}, status={session[7]}, synced={session[8]}")

# 检查behavior_events表
cursor.execute("SELECT COUNT(*) FROM behavior_events")
event_count = cursor.fetchone()[0]
print(f"\nbehavior_events表: {event_count}条记录")

# 检查focus_records表
cursor.execute("SELECT COUNT(*) FROM focus_records")
focus_count = cursor.fetchone()[0]
print(f"focus_records表: {focus_count}条记录")

conn.close()
print("\n完成！")
