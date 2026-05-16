"""
Week 6 Day 4 快速测试脚本
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data.local_db import DatabaseManager
from data.data_exporter import DataExporter
from data.data_backup import DataBackup
from data.data_cleaner import DataCleaner
from datetime import datetime, timedelta


def quick_test():
    """快速测试"""
    print("=" * 60)
    print("Week 6 Day 4 - 数据管理功能快速测试")
    print("=" * 60)
    
    user_id = 1
    
    # 1. 测试数据导出
    print("\n【1/4】测试数据导出模块")
    try:
        db = DatabaseManager()
        exporter = DataExporter(db)
        
        start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        end_date = datetime.now().strftime('%Y-%m-%d')
        
        summary = exporter.get_export_summary(user_id, start_date, end_date)
        print(f"✓ 数据导出模块正常")
        print(f"  - 会话数: {summary['session_count']}")
        print(f"  - 事件数: {summary['event_count']}")
        
        db.close()
    except Exception as e:
        print(f"✗ 数据导出模块失败: {e}")
        return False
    
    # 2. 测试数据备份
    print("\n【2/4】测试数据备份模块")
    try:
        db = DatabaseManager()
        backup_manager = DataBackup(db)
        
        backups = backup_manager.list_backups(user_id)
        print(f"✓ 数据备份模块正常")
        print(f"  - 现有备份数: {len(backups)}")
        
        db.close()
    except Exception as e:
        print(f"✗ 数据备份模块失败: {e}")
        return False
    
    # 3. 测试数据清理
    print("\n【3/4】测试数据清理模块")
    try:
        db = DatabaseManager()
        cleaner = DataCleaner(db)
        
        info = cleaner.get_storage_info(user_id)
        print(f"✓ 数据清理模块正常")
        print(f"  - 数据库大小: {info['db_size_mb']:.2f} MB")
        print(f"  - 总会话数: {info['sessions']['total']}")
        
        db.close()
    except Exception as e:
        print(f"✗ 数据清理模块失败: {e}")
        return False
    
    # 4. 测试UI集成
    print("\n【4/4】测试UI集成")
    try:
        from ui.data_management_dialog import DataManagementDialog
        print(f"✓ UI模块导入成功")
        print(f"  - DataManagementDialog 可用")
    except Exception as e:
        print(f"✗ UI模块导入失败: {e}")
        return False
    
    return True


def main():
    """主函数"""
    success = quick_test()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ 所有快速测试通过！")
        print("\n数据管理功能模块:")
        print("  ✓ data_exporter.py - 数据导出")
        print("  ✓ data_backup.py - 数据备份")
        print("  ✓ data_cleaner.py - 数据清理")
        print("  ✓ data_management_dialog.py - UI对话框")
        print("  ✓ 主窗口集成完成")
        print("\n可以运行完整测试: python test_data_management.py")
    else:
        print("✗ 测试失败，请检查错误信息")
        sys.exit(1)
    print("=" * 60)


if __name__ == '__main__':
    main()

