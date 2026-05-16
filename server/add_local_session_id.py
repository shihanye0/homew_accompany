"""
添加local_session_id字段到study_sessions表
"""

import pymysql
from urllib.parse import urlparse
from app.config import settings

def parse_database_url(url: str):
    """解析数据库URL"""
    # mysql+pymysql://root:@localhost:3306/homework_accompany?charset=utf8mb4
    parsed = urlparse(url)
    
    # 移除scheme中的驱动部分
    scheme = parsed.scheme.split('+')[0]
    
    return {
        'host': parsed.hostname or 'localhost',
        'port': parsed.port or 3306,
        'user': parsed.username or 'root',
        'password': parsed.password or '',
        'database': parsed.path.lstrip('/').split('?')[0]
    }

def add_local_session_id_column():
    """添加local_session_id列"""
    try:
        # 解析数据库URL
        db_config = parse_database_url(settings.DATABASE_URL)
        
        # 连接数据库
        connection = pymysql.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # 检查列是否已存在
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = %s 
            AND TABLE_NAME = 'study_sessions' 
            AND COLUMN_NAME = 'local_session_id'
        """, (db_config['database'],))
        
        exists = cursor.fetchone()[0]
        
        if exists:
            print("✓ local_session_id列已存在")
        else:
            # 添加列
            cursor.execute("""
                ALTER TABLE study_sessions 
                ADD COLUMN local_session_id VARCHAR(100) NULL UNIQUE
                AFTER user_id
            """)
            
            # 添加索引
            cursor.execute("""
                CREATE INDEX idx_local_session_id 
                ON study_sessions(local_session_id)
            """)
            
            connection.commit()
            print("✓ 成功添加local_session_id列和索引")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"✗ 添加列失败: {e}")
        raise

if __name__ == "__main__":
    print("开始添加local_session_id列...")
    add_local_session_id_column()
    print("完成！")
