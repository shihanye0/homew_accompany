"""
检查数据库数据
"""

import pymysql
from urllib.parse import urlparse
from app.config import settings

def parse_database_url(url: str):
    """解析数据库URL"""
    parsed = urlparse(url)
    return {
        'host': parsed.hostname or 'localhost',
        'port': parsed.port or 3306,
        'user': parsed.username or 'root',
        'password': parsed.password or '',
        'database': parsed.path.lstrip('/').split('?')[0]
    }

def check_database():
    """检查数据库数据"""
    try:
        db_config = parse_database_url(settings.DATABASE_URL)
        
        connection = pymysql.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # 检查表
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"\n数据库表: {len(tables)}个")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 检查users表
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        print(f"\nusers表: {user_count}条记录")
        
        # 检查study_sessions表
        cursor.execute("SELECT COUNT(*) FROM study_sessions")
        session_count = cursor.fetchone()[0]
        print(f"study_sessions表: {session_count}条记录")
        
        # 检查最新的会话
        cursor.execute("""
            SELECT id, user_id, local_session_id, start_time, end_time, duration, focus_score, status
            FROM study_sessions
            ORDER BY id DESC
            LIMIT 5
        """)
        sessions = cursor.fetchall()
        print(f"\n最新的5条会话记录:")
        for session in sessions:
            print(f"  ID={session[0]}, user_id={session[1]}, local_session_id={session[2]}, "
                  f"duration={session[5]}, focus_score={session[6]}, status={session[7]}")
        
        # 检查behavior_events表
        cursor.execute("SELECT COUNT(*) FROM behavior_events")
        event_count = cursor.fetchone()[0]
        print(f"\nbehavior_events表: {event_count}条记录")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"✗ 检查失败: {e}")
        raise

if __name__ == "__main__":
    print("检查数据库数据...")
    check_database()
    print("\n完成！")
