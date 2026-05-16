"""
从SQLite迁移数据到MySQL
"""

import sqlite3
import pymysql
from datetime import datetime
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

# MySQL配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "root"  # 请修改为你的MySQL密码
DATABASE_NAME = "homework_accompany"

# SQLite数据库路径
SQLITE_DB = "homework_accompany.db"


def migrate_data():
    """迁移数据"""
    print("=" * 60)
    print("SQLite → MySQL 数据迁移工具")
    print("=" * 60)
    print()
    
    # 1. 连接SQLite
    print("1️⃣  连接SQLite数据库...")
    try:
        sqlite_conn = sqlite3.connect(SQLITE_DB)
        sqlite_conn.row_factory = sqlite3.Row
        sqlite_cursor = sqlite_conn.cursor()
        print("   ✅ SQLite连接成功")
    except Exception as e:
        print(f"   ❌ SQLite连接失败: {e}")
        return False
    
    # 2. 连接MySQL
    print()
    print("2️⃣  连接MySQL数据库...")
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
        print("   ✅ MySQL连接成功")
    except Exception as e:
        print(f"   ❌ MySQL连接失败: {e}")
        print()
        print("   请确保：")
        print("   1. MySQL服务正在运行")
        print("   2. 数据库 'homework_accompany' 已创建")
        print("   3. 用户名和密码正确")
        sqlite_conn.close()
        return False
    
    try:
        # 3. 迁移用户数据
        print()
        print("3️⃣  迁移用户数据...")
        sqlite_cursor.execute("SELECT * FROM users")
        users = sqlite_cursor.fetchall()
        
        user_count = 0
        user_id_map = {}  # 旧ID -> 新ID映射
        
        for user in users:
            try:
                mysql_cursor.execute("""
                    INSERT INTO users 
                    (username, nickname, phone, hashed_password, is_active, is_superuser, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    user['username'],
                    user['nickname'],
                    user['phone'],
                    user['hashed_password'],
                    user['is_active'],
                    user['is_superuser'],
                    user['created_at'],
                    user['updated_at']
                ))
                new_user_id = mysql_cursor.lastrowid
                user_id_map[user['id']] = new_user_id
                user_count += 1
                print(f"   ✓ 迁移用户: {user['username']} (ID: {user['id']} → {new_user_id})")
            except pymysql.IntegrityError as e:
                if "Duplicate entry" in str(e):
                    print(f"   ⚠️  用户已存在: {user['username']}")
                    # 获取已存在用户的ID
                    mysql_cursor.execute("SELECT id FROM users WHERE username = %s", (user['username'],))
                    existing_user = mysql_cursor.fetchone()
                    if existing_user:
                        user_id_map[user['id']] = existing_user['id']
                else:
                    raise
        
        mysql_conn.commit()
        print(f"   ✅ 成功迁移 {user_count} 个用户")
        
        # 4. 迁移学习会话数据
        print()
        print("4️⃣  迁移学习会话数据...")
        sqlite_cursor.execute("SELECT * FROM study_sessions")
        sessions = sqlite_cursor.fetchall()
        
        session_count = 0
        session_id_map = {}  # 旧ID -> 新ID映射
        
        for session in sessions:
            try:
                # 映射用户ID
                new_user_id = user_id_map.get(session['user_id'])
                if not new_user_id:
                    print(f"   ⚠️  跳过会话 {session['id']}: 用户ID {session['user_id']} 不存在")
                    continue
                
                mysql_cursor.execute("""
                    INSERT INTO study_sessions 
                    (user_id, local_session_id, start_time, end_time, duration, focus_score, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    new_user_id,
                    session.get('local_session_id'),
                    session['start_time'],
                    session['end_time'],
                    session['duration'],
                    session['focus_score'],
                    session['status'],
                    session['created_at']
                ))
                new_session_id = mysql_cursor.lastrowid
                session_id_map[session['id']] = new_session_id
                session_count += 1
            except Exception as e:
                print(f"   ⚠️  迁移会话 {session['id']} 失败: {e}")
        
        mysql_conn.commit()
        print(f"   ✅ 成功迁移 {session_count} 个学习会话")
        
        # 5. 迁移行为事件数据
        print()
        print("5️⃣  迁移行为事件数据...")
        sqlite_cursor.execute("SELECT * FROM behavior_events")
        events = sqlite_cursor.fetchall()
        
        event_count = 0
        for event in events:
            try:
                # 映射会话ID
                new_session_id = session_id_map.get(event['session_id'])
                if not new_session_id:
                    continue
                
                mysql_cursor.execute("""
                    INSERT INTO behavior_events 
                    (session_id, event_type, severity, duration, timestamp, metadata, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    new_session_id,
                    event['event_type'],
                    event['severity'],
                    event['duration'],
                    event['timestamp'],
                    event.get('metadata'),
                    event['created_at']
                ))
                event_count += 1
            except Exception as e:
                print(f"   ⚠️  迁移事件失败: {e}")
        
        mysql_conn.commit()
        print(f"   ✅ 成功迁移 {event_count} 个行为事件")
        
        # 6. 迁移统计数据（如果存在）
        print()
        print("6️⃣  迁移统计数据...")
        try:
            sqlite_cursor.execute("SELECT * FROM statistics")
            statistics = sqlite_cursor.fetchall()
            
            stats_count = 0
            for stat in statistics:
                try:
                    # 映射用户ID
                    new_user_id = user_id_map.get(stat['user_id'])
                    if not new_user_id:
                        continue
                    
                    mysql_cursor.execute("""
                        INSERT INTO statistics 
                        (user_id, date, total_study_time, average_focus_score, session_count, alert_count, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                        total_study_time = VALUES(total_study_time),
                        average_focus_score = VALUES(average_focus_score),
                        session_count = VALUES(session_count),
                        alert_count = VALUES(alert_count),
                        updated_at = VALUES(updated_at)
                    """, (
                        new_user_id,
                        stat['date'],
                        stat['total_study_time'],
                        stat['average_focus_score'],
                        stat['session_count'],
                        stat['alert_count'],
                        stat['created_at'],
                        stat['updated_at']
                    ))
                    stats_count += 1
                except Exception as e:
                    print(f"   ⚠️  迁移统计数据失败: {e}")
            
            mysql_conn.commit()
            print(f"   ✅ 成功迁移 {stats_count} 条统计数据")
        except sqlite3.OperationalError:
            print("   ⚠️  statistics表不存在，跳过")
        
        # 7. 验证迁移结果
        print()
        print("7️⃣  验证迁移结果...")
        
        mysql_cursor.execute("SELECT COUNT(*) as count FROM users")
        mysql_user_count = mysql_cursor.fetchone()['count']
        print(f"   MySQL用户数: {mysql_user_count}")
        
        mysql_cursor.execute("SELECT COUNT(*) as count FROM study_sessions")
        mysql_session_count = mysql_cursor.fetchone()['count']
        print(f"   MySQL会话数: {mysql_session_count}")
        
        mysql_cursor.execute("SELECT COUNT(*) as count FROM behavior_events")
        mysql_event_count = mysql_cursor.fetchone()['count']
        print(f"   MySQL事件数: {mysql_event_count}")
        
        print()
        print("=" * 60)
        print("✅ 数据迁移完成！")
        print("=" * 60)
        print()
        print("下一步：")
        print("1. 备份SQLite数据库（以防万一）")
        print("2. 更新 .env 文件使用MySQL配置")
        print("3. 重启服务器")
        print("4. 测试登录功能")
        
        return True
        
    except Exception as e:
        print()
        print(f"❌ 迁移过程中出错: {e}")
        import traceback
        traceback.print_exc()
        mysql_conn.rollback()
        return False
        
    finally:
        sqlite_conn.close()
        mysql_conn.close()
        print()
        print("✅ 已关闭数据库连接")


if __name__ == "__main__":
    print()
    print("⚠️  重要提示：")
    print("1. 请确保MySQL服务正在运行")
    print("2. 请确保已创建 'homework_accompany' 数据库")
    print("3. 请确保已在脚本中设置正确的MySQL密码")
    print("4. 建议先备份SQLite数据库")
    print()
    
    response = input("是否继续迁移？(y/n): ")
    if response.lower() == 'y':
        success = migrate_data()
        sys.exit(0 if success else 1)
    else:
        print("已取消迁移")
        sys.exit(0)
