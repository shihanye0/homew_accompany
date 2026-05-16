"""自动迁移SQLite数据到MySQL"""
import sqlite3
import pymysql
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

# MySQL配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "root"
DATABASE_NAME = "homework_accompany"
SQLITE_DB = "homework_accompany.db"

print("=" * 60)
print("SQLite → MySQL 数据迁移")
print("=" * 60)
print()

# 连接SQLite
try:
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    print("✓ SQLite连接成功")
except Exception as e:
    print(f"✗ SQLite连接失败: {e}")
    sys.exit(1)

# 连接MySQL
try:
    mysql_conn = pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=DATABASE_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    mysql_cursor = mysql_conn.cursor()
    print("✓ MySQL连接成功")
    print()
except Exception as e:
    print(f"✗ MySQL连接失败: {e}")
    sqlite_conn.close()
    sys.exit(1)

try:
    # 迁移用户
    print("迁移用户数据...")
    sqlite_cursor.execute("SELECT * FROM users")
    users = sqlite_cursor.fetchall()
    
    user_count = 0
    user_id_map = {}
    
    for user in users:
        try:
            mysql_cursor.execute("""
                INSERT INTO users 
                (username, nickname, phone, hashed_password, is_active, is_superuser, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                user['username'], user['nickname'], user['phone'], user['hashed_password'],
                user['is_active'], user['is_superuser'], user['created_at'], user['updated_at']
            ))
            new_user_id = mysql_cursor.lastrowid
            user_id_map[user['id']] = new_user_id
            user_count += 1
            print(f"  ✓ {user['username']} (ID: {user['id']} → {new_user_id})")
        except pymysql.IntegrityError as e:
            if "Duplicate entry" in str(e):
                mysql_cursor.execute("SELECT id FROM users WHERE username = %s", (user['username'],))
                existing_user = mysql_cursor.fetchone()
                if existing_user:
                    user_id_map[user['id']] = existing_user['id']
                    print(f"  ⚠ {user['username']} 已存在")
    
    mysql_conn.commit()
    print(f"✓ 迁移了 {user_count} 个用户\n")
    
    # 迁移会话
    print("迁移学习会话...")
    sqlite_cursor.execute("SELECT * FROM study_sessions")
    sessions = sqlite_cursor.fetchall()
    
    session_count = 0
    session_id_map = {}
    
    for session in sessions:
        try:
            new_user_id = user_id_map.get(session['user_id'])
            if not new_user_id:
                continue
            
            # 处理可能不存在的字段
            local_session_id = session['local_session_id'] if 'local_session_id' in session.keys() else None
            
            mysql_cursor.execute("""
                INSERT INTO study_sessions 
                (user_id, local_session_id, start_time, end_time, duration, focus_score, status, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                new_user_id, local_session_id, session['start_time'],
                session['end_time'], session['duration'], session['focus_score'],
                session['status'], session['created_at']
            ))
            new_session_id = mysql_cursor.lastrowid
            session_id_map[session['id']] = new_session_id
            session_count += 1
        except Exception as e:
            print(f"  ⚠ 会话 {session['id']} 失败: {e}")
    
    mysql_conn.commit()
    print(f"✓ 迁移了 {session_count} 个会话\n")
    
    # 迁移事件
    print("迁移行为事件...")
    sqlite_cursor.execute("SELECT * FROM behavior_events")
    events = sqlite_cursor.fetchall()
    
    event_count = 0
    for event in events:
        try:
            new_session_id = session_id_map.get(event['session_id'])
            if not new_session_id:
                continue
            
            # 处理可能不存在的字段
            metadata = event['metadata'] if 'metadata' in event.keys() else None
            
            mysql_cursor.execute("""
                INSERT INTO behavior_events 
                (session_id, event_type, severity, duration, timestamp, event_metadata, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                new_session_id, event['event_type'], event['severity'],
                event['duration'], event['timestamp'], metadata,
                event['created_at']
            ))
            event_count += 1
        except Exception as e:
            print(f"  ⚠ 事件失败: {e}")
    
    mysql_conn.commit()
    print(f"✓ 迁移了 {event_count} 个事件\n")
    
    print("=" * 60)
    print("✓ 迁移完成！")
    print("=" * 60)
    print(f"用户: {user_count}")
    print(f"会话: {session_count}")
    print(f"事件: {event_count}")
    
except Exception as e:
    print(f"\n✗ 迁移失败: {e}")
    import traceback
    traceback.print_exc()
    mysql_conn.rollback()
finally:
    sqlite_conn.close()
    mysql_conn.close()
