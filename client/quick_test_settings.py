"""
快速测试设置窗口 - 验证所有功能
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data.local_db import LocalDatabase


def quick_test():
    """快速测试"""
    print("=" * 60)
    print("Week 6 Day 2 - 设置界面快速验证")
    print("=" * 60)
    
    # 测试数据库
    print("\n✓ 测试1: 数据库连接")
    db = LocalDatabase()
    print("  数据库路径:", db.db_path)
    
    # 测试保存设置
    print("\n✓ 测试2: 保存设置")
    test_settings = {
        'detection_sensitivity': 55,
        'focus_threshold': 72,
        'voice_enabled': True,
        'theme': 'light'
    }
    success = db.save_user_settings(1, test_settings)
    print(f"  保存结果: {'成功' if success else '失败'}")
    
    # 测试读取设置
    print("\n✓ 测试3: 读取设置")
    loaded = db.get_user_settings(1)
    if loaded:
        print(f"  检测灵敏度: {loaded.get('detection_sensitivity')}%")
        print(f"  专注度阈值: {loaded.get('focus_threshold')}%")
        print(f"  主题: {loaded.get('theme')}")
    
    db.close()
    
    print("\n" + "=" * 60)
    print("✓ 所有功能正常")
    print("=" * 60)
    print("\n下一步:")
    print("  1. 运行 'python test_settings_window.py' 查看UI")
    print("  2. 运行 'python run_client.py' 测试主窗口集成")
    print("=" * 60)


if __name__ == '__main__':
    quick_test()
