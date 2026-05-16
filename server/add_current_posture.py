"""
添加current_posture字段到study_sessions表
"""

import sys
from sqlalchemy import text
from app.database import engine

def add_current_posture_column():
    """添加current_posture字段"""
    with engine.connect() as conn:
        try:
            # 添加字段
            conn.execute(text("""
                ALTER TABLE study_sessions
                ADD COLUMN current_posture VARCHAR(100) DEFAULT '未检测'
            """))
            conn.commit()
            print("✓ current_posture字段添加成功")
            return True
        except Exception as e:
            if "Duplicate column name" in str(e):
                print("✓ current_posture字段已存在")
                return True
            print(f"✗ 添加字段失败: {e}")
            return False

if __name__ == "__main__":
    print("=" * 60)
    print("添加current_posture字段到study_sessions表")
    print("=" * 60)
    
    success = add_current_posture_column()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ 迁移完成")
    else:
        print("✗ 迁移失败")
    print("=" * 60)
