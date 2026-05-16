"""
删除messages表的is_delivered列

这个脚本用于从数据库中删除不再使用的is_delivered列
执行前请确保已备份数据库
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.config import settings


def remove_is_delivered_column():
    """删除is_delivered列"""
    
    print("=" * 60)
    print("删除messages表的is_delivered列")
    print("=" * 60)
    
    # 创建数据库引擎
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # 检查列是否存在
            print("\n1. 检查is_delivered列是否存在...")
            result = conn.execute(text("""
                SELECT COUNT(*) 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'messages' 
                AND COLUMN_NAME = 'is_delivered'
            """))
            
            column_exists = result.scalar() > 0
            
            if not column_exists:
                print("✓ is_delivered列不存在，无需删除")
                return
            
            print("✓ is_delivered列存在")
            
            # 删除列
            print("\n2. 删除is_delivered列...")
            conn.execute(text("""
                ALTER TABLE messages DROP COLUMN is_delivered
            """))
            conn.commit()
            
            print("✓ is_delivered列已删除")
            
            # 验证删除
            print("\n3. 验证删除结果...")
            result = conn.execute(text("""
                SELECT COUNT(*) 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'messages' 
                AND COLUMN_NAME = 'is_delivered'
            """))
            
            if result.scalar() == 0:
                print("✓ 验证成功：is_delivered列已被删除")
            else:
                print("✗ 验证失败：is_delivered列仍然存在")
                return
            
            # 显示当前表结构
            print("\n4. 当前messages表结构:")
            result = conn.execute(text("""
                DESCRIBE messages
            """))
            
            for row in result:
                print(f"  - {row[0]}: {row[1]}")
            
            print("\n" + "=" * 60)
            print("✓ 迁移完成！")
            print("=" * 60)
            
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    print("\n⚠️  警告：此操作将修改数据库结构")
    print("建议在执行前备份数据库\n")
    
    response = input("确认继续？(yes/no): ")
    if response.lower() != 'yes':
        print("操作已取消")
        sys.exit(0)
    
    remove_is_delivered_column()
