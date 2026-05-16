"""
添加is_read字段到messages表
"""

import sqlite3
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from utils.paths import get_database_file


def add_is_read_column():
    """添加is_read字段到messages表"""
    db_path = str(get_database_file())
    print(f"数据库路径: {db_path}")
    
    if not os.path.exists(db_path):
        print("✗ 数据库文件不存在")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查字段是否已存在
        cursor.execute("PRAGMA table_info(messages)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'is_read' in columns:
            print("✓ is_read字段已存在，无需添加")
            conn.close()
            return True
        
        # 添加字段
        print("正在添加is_read字段...")
        cursor.execute("""
            ALTER TABLE messages
            ADD COLUMN is_read BOOLEAN DEFAULT 0
        """)
        conn.commit()
        
        print("✓ is_read字段添加成功")
        
        # 验证
        cursor.execute("PRAGMA table_info(messages)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'is_read' in columns:
            print("✓ 验证成功：is_read字段已添加")
            conn.close()
            return True
        else:
            print("✗ 验证失败：is_read字段未添加")
            conn.close()
            return False
            
    except Exception as e:
        print(f"✗ 添加字段失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("添加is_read字段到messages表")
    print("=" * 60)
    
    success = add_is_read_column()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ 迁移完成")
    else:
        print("✗ 迁移失败")
    print("=" * 60)
