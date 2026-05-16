"""
测试数据管理功能
"""

import sys
import os
from datetime import datetime, timedelta

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data.local_db import DatabaseManager
from data.data_exporter import DataExporter
from data.data_backup import DataBackup
from data.data_cleaner import DataCleaner


def create_test_data(db: DatabaseManager, user_id: int):
    """创建测试数据"""
    print("\n=== 创建测试数据 ===")
    
    # 创建多个测试会话
    for i in range(10):
        date = datetime.now() - timedelta(days=i)
        
        session_id = db.create_session(
            local_session_id=f"test-session-{i}",
            user_id=user_id,
            start_time=date
        )
        
        # 更新会话
        db.update_session(
            session_id=session_id,
            end_time=date + timedelta(hours=1),
            duration=3600,
            focus_score=70.0 + i * 2,
            status='completed'
        )
        
        # 添加事件
        for j in range(5):
            db.add_event(
                session_id=session_id,
                event_type='head_down',
                severity='medium',
                duration=10,
                timestamp=date + timedelta(minutes=j * 10)
            )
        
        # 添加专注度记录
        for j in range(10):
            db.add_focus_record(
                session_id=session_id,
                focus_score=70.0 + j * 2,
                timestamp=date + timedelta(minutes=j * 5)
            )
        
        # 标记部分会话为已同步
        if i % 2 == 0:
            db.mark_session_synced(session_id, server_session_id=1000 + i)
    
    print(f"✓ 创建了 10 个测试会话")


def test_data_exporter():
    """测试数据导出"""
    print("\n=== 测试数据导出 ===")
    
    db = DatabaseManager()
    exporter = DataExporter(db)
    user_id = 1
    
    # 创建测试数据
    create_test_data(db, user_id)
    
    # 测试导出摘要
    print("\n1. 测试导出摘要")
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    end_date = datetime.now().strftime('%Y-%m-%d')
    
    summary = exporter.get_export_summary(user_id, start_date, end_date)
    print(f"✓ 导出摘要:")
    print(f"  - 会话数: {summary['session_count']}")
    print(f"  - 事件数: {summary['event_count']}")
    print(f"  - 专注度记录数: {summary['focus_count']}")
    
    # 测试导出CSV
    print("\n2. 测试导出CSV")
    csv_path = "test_export_sessions.csv"
    success = exporter.export_sessions_to_csv(user_id, start_date, end_date, csv_path)
    assert success, "CSV导出失败"
    print(f"✓ CSV导出成功: {csv_path}")
    
    # 测试导出Excel
    print("\n3. 测试导出Excel")
    excel_path = "test_export_data.xlsx"
    success = exporter.export_to_excel(user_id, start_date, end_date, excel_path)
    assert success, "Excel导出失败"
    print(f"✓ Excel导出成功: {excel_path}")
    
    # 测试导出统计
    print("\n4. 测试导出统计")
    stats_path = "test_export_statistics.csv"
    success = exporter.export_statistics(user_id, start_date, end_date, stats_path)
    assert success, "统计导出失败"
    print(f"✓ 统计导出成功: {stats_path}")
    
    db.close()


def test_data_backup():
    """测试数据备份"""
    print("\n=== 测试数据备份 ===")
    
    db = DatabaseManager()
    backup_manager = DataBackup(db)
    user_id = 1
    
    # 测试创建备份
    print("\n1. 测试创建备份")
    backup_path = backup_manager.create_backup(user_id, 'manual', '测试备份')
    assert backup_path is not None, "创建备份失败"
    print(f"✓ 备份创建成功: {backup_path}")
    
    # 测试列出备份
    print("\n2. 测试列出备份")
    backups = backup_manager.list_backups(user_id)
    print(f"✓ 找到 {len(backups)} 个备份")
    for backup in backups:
        print(f"  - ID: {backup['id']}, 时间: {backup['backup_date']}, "
              f"类型: {backup['backup_type']}, 存在: {backup.get('exists', False)}")
    
    # 测试获取备份信息
    print("\n3. 测试获取备份信息")
    if backup_path:
        info = backup_manager.get_backup_info(backup_path)
        if info:
            print(f"✓ 备份信息:")
            print(f"  - 用户ID: {info['user_id']}")
            print(f"  - 备份时间: {info['backup_time']}")
            print(f"  - 文件大小: {info['file_size_mb']:.2f} MB")
    
    # 测试自动备份
    print("\n4. 测试自动备份")
    success = backup_manager.auto_backup(user_id, max_backups=3)
    assert success, "自动备份失败"
    print(f"✓ 自动备份成功")
    
    # 再次列出备份
    backups = backup_manager.list_backups(user_id)
    print(f"✓ 现在有 {len(backups)} 个备份")
    
    db.close()


def test_data_cleaner():
    """测试数据清理"""
    print("\n=== 测试数据清理 ===")
    
    db = DatabaseManager()
    cleaner = DataCleaner(db)
    user_id = 1
    
    # 测试获取存储信息
    print("\n1. 测试获取存储信息")
    info = cleaner.get_storage_info(user_id)
    print(f"✓ 存储信息:")
    print(f"  - 数据库大小: {info['db_size_mb']:.2f} MB")
    print(f"  - 总会话数: {info['sessions']['total']}")
    print(f"  - 已同步: {info['sessions']['synced']}")
    print(f"  - 未同步: {info['sessions']['unsynced']}")
    print(f"  - 事件数: {info['event_count']}")
    print(f"  - 专注度记录数: {info['focus_count']}")
    
    # 测试清理已同步数据
    print("\n2. 测试清理已同步数据")
    result = cleaner.clean_synced_data(user_id, days_to_keep=7)
    print(f"✓ 清理结果:")
    print(f"  - 删除会话: {result['deleted_sessions']}")
    print(f"  - 删除事件: {result['deleted_events']}")
    print(f"  - 删除专注度记录: {result['deleted_focus']}")
    
    # 测试清理未完成会话
    print("\n3. 测试清理未完成会话")
    count = cleaner.clean_incomplete_sessions(user_id)
    print(f"✓ 清理了 {count} 个未完成会话")
    
    # 测试优化数据库
    print("\n4. 测试优化数据库")
    success = cleaner.vacuum_database()
    assert success, "数据库优化失败"
    print(f"✓ 数据库优化成功")
    
    # 再次获取存储信息
    print("\n5. 清理后的存储信息")
    info = cleaner.get_storage_info(user_id)
    print(f"✓ 存储信息:")
    print(f"  - 数据库大小: {info['db_size_mb']:.2f} MB")
    print(f"  - 总会话数: {info['sessions']['total']}")
    print(f"  - 事件数: {info['event_count']}")
    
    db.close()


def test_ui():
    """测试UI"""
    print("\n=== 测试数据管理UI ===")
    
    from PyQt6.QtWidgets import QApplication
    from ui.data_management_dialog import DataManagementDialog
    
    app = QApplication(sys.argv)
    
    # 创建对话框
    dialog = DataManagementDialog(user_id=1)
    dialog.show()
    
    print("✓ 数据管理对话框已打开")
    print("  请在UI中测试各项功能")
    
    sys.exit(app.exec())


def main():
    """主函数"""
    print("=" * 60)
    print("数据管理功能测试")
    print("=" * 60)
    
    try:
        # 测试数据导出
        test_data_exporter()
        
        # 测试数据备份
        test_data_backup()
        
        # 测试数据清理
        test_data_cleaner()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试通过！")
        print("=" * 60)
        
        # 询问是否测试UI
        print("\n是否测试UI？(y/n): ", end='')
        choice = input().strip().lower()
        if choice == 'y':
            test_ui()
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

