"""
添加from_nickname字段到messages表

这个脚本用于修复旧数据库中缺少from_nickname字段的问题。
"""

import sqlite3
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from utils.paths import get_database_file


def add_from_nickname_column():
    """添加from_nickname字段到messages表"""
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
        
        if 'from_nickname' in columns:
            print("✓ from_nickname字段已存在，无需添加")
            conn.close()
            return True
        
        # 添加字段
        print("正在添加from_nickname字段...")
        cursor.execute("""
            ALTER TABLE messages
            ADD COLUMN from_nickname TEXT DEFAULT '家长'
        """)
        conn.commit()
        
        print("✓ from_nickname字段添加成功")
        
        # 验证
        cursor.execute("PRAGMA table_info(messages)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'from_nickname' in columns:
            print("✓ 验证成功：from_nickname字段已添加")
            conn.close()
            return True
        else:
            print("✗ 验证失败：from_nickname字段未添加")
            conn.close()
            return False
            
    except Exception as e:
        print(f"✗ 添加字段失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("添加from_nickname字段到messages表")
    print("=" * 60)
    
    success = add_from_nickname_column()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ 迁移完成")
    else:
        print("✗ 迁移失败")
    print("=" * 60)
