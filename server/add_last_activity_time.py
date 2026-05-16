"""
添加 last_activity_time 字段到 study_sessions 表

这个脚本用于修复轮询方案实现后的数据库结构问题。
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.config import settings

def add_last_activity_time_column():
    """添加 last_activity_time 列到 study_sessions 表"""
    
    engine = create_engine(settings.DATABASE_URL)
    
    with engine.connect() as conn:
        try:
            # 检查列是否已存在
            result = conn.execute(text("""
                SELECT COUNT(*) as count
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'study_sessions'
                AND COLUMN_NAME = 'last_activity_time'
            """))
            
            count = result.fetchone()[0]
            
            if count > 0:
                print("✓ last_activity_time 列已存在，无需添加")
                return
            
            # 添加列
            print("正在添加 last_activity_time 列...")
            conn.execute(text("""
                ALTER TABLE study_sessions
                ADD COLUMN last_activity_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            """))
            
            # 初始化现有记录的 last_activity_time
            print("正在初始化现有记录的 last_activity_time...")
            conn.execute(text("""
                UPDATE study_sessions
                SET last_activity_time = COALESCE(updated_at, created_at, start_time)
                WHERE last_activity_time IS NULL
            """))
            
            conn.commit()
            print("✓ last_activity_time 列添加成功")
            
        except Exception as e:
            print(f"✗ 添加列失败: {e}")
            conn.rollback()
            raise

if __name__ == "__main__":
    print("=" * 60)
    print("添加 last_activity_time 字段到 study_sessions 表")
    print("=" * 60)
    
    try:
        add_last_activity_time_column()
        print("\n✓ 数据库迁移完成")
    except Exception as e:
        print(f"\n✗ 数据库迁移失败: {e}")
        sys.exit(1)
