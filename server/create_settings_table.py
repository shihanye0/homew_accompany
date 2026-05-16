"""
创建用户设置表的迁移脚本
"""

import sys
from sqlalchemy import create_engine, text
from app.config import settings
from app.models.settings import UserSettings
from app.database import Base

def create_settings_table():
    """创建用户设置表"""
    print("正在连接数据库...")
    engine = create_engine(settings.DATABASE_URL)
    
    print("正在创建 user_settings 表...")
    
    # 创建表
    Base.metadata.create_all(bind=engine, tables=[UserSettings.__table__])
    
    print("✅ user_settings 表创建成功！")
    
    # 验证表是否存在
    with engine.connect() as conn:
        result = conn.execute(text("SHOW TABLES LIKE 'user_settings'"))
        if result.fetchone():
            print("✅ 验证成功：user_settings 表已存在")
            
            # 显示表结构
            result = conn.execute(text("DESCRIBE user_settings"))
            print("\n表结构：")
            print("-" * 80)
            for row in result:
                print(f"  {row[0]:<30} {row[1]:<20} {row[2]:<10}")
            print("-" * 80)
        else:
            print("❌ 验证失败：user_settings 表不存在")
            return False
    
    return True

if __name__ == "__main__":
    try:
        success = create_settings_table()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ 创建表失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
