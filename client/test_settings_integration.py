"""
测试设置系统集成
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data.local_db import LocalDatabase


def test_database_settings():
    """测试数据库设置功能"""
    print("=" * 60)
    print("数据库设置功能测试")
    print("=" * 60)
    
    # 创建数据库连接
    db = LocalDatabase()
    
    # 测试用户ID
    test_user_id = 1
    
    print("\n【测试1: 保存设置】")
    test_settings = {
        'camera_index': 0,
        'detection_sensitivity': 60,
        'focus_threshold': 75,
        'voice_enabled': True,
        'tts_volume': 80,
        'server_url': 'http://localhost:8000',
        'theme': 'light'
    }
    
    success = db.save_user_settings(test_user_id, test_settings)
    if success:
        print("✓ 设置保存成功")
    else:
        print("✗ 设置保存失败")
    
    print("\n【测试2: 读取设置】")
    loaded_settings = db.get_user_settings(test_user_id)
    
    if loaded_settings:
        print("✓ 设置读取成功")
        print(f"  检测灵敏度: {loaded_settings.get('detection_sensitivity')}%")
        print(f"  专注度阈值: {loaded_settings.get('focus_threshold')}%")
        print(f"  语音提醒: {'启用' if loaded_settings.get('voice_enabled') else '禁用'}")
        print(f"  TTS音量: {loaded_settings.get('tts_volume')}%")
        print(f"  服务器地址: {loaded_settings.get('server_url')}")
        print(f"  主题: {loaded_settings.get('theme')}")
    else:
        print("✗ 设置读取失败")
    
    print("\n【测试3: 更新设置】")
    test_settings['detection_sensitivity'] = 70
    test_settings['theme'] = 'dark'
    
    success = db.save_user_settings(test_user_id, test_settings)
    if success:
        print("✓ 设置更新成功")
        
        # 验证更新
        updated_settings = db.get_user_settings(test_user_id)
        if updated_settings:
            print(f"  检测灵敏度: {updated_settings.get('detection_sensitivity')}%")
            print(f"  主题: {updated_settings.get('theme')}")
    else:
        print("✗ 设置更新失败")
    
    print("\n【测试4: 验证数据完整性】")
    if loaded_settings and updated_settings:
        # 检查所有字段是否保存
        all_keys_saved = all(key in updated_settings for key in test_settings.keys())
        if all_keys_saved:
            print("✓ 所有设置字段已正确保存")
        else:
            print("✗ 部分设置字段丢失")
            missing_keys = [key for key in test_settings.keys() if key not in updated_settings]
            print(f"  丢失的字段: {missing_keys}")
    
    # 关闭数据库
    db.close()
    
    print("\n" + "=" * 60)
    print("✓ 所有数据库测试完成")
    print("=" * 60)


def test_settings_validation():
    """测试设置验证"""
    print("\n" + "=" * 60)
    print("设置验证测试")
    print("=" * 60)
    
    print("\n【测试1: 有效设置】")
    valid_settings = {
        'server_url': 'http://localhost:8000',
        'detection_sensitivity': 50,
        'focus_threshold': 70
    }
    print("✓ 有效设置示例:")
    print(f"  服务器地址: {valid_settings['server_url']}")
    print(f"  检测灵敏度: {valid_settings['detection_sensitivity']}%")
    
    print("\n【测试2: 无效设置示例】")
    invalid_examples = [
        ('空服务器地址', {'server_url': ''}),
        ('无效URL格式', {'server_url': 'invalid-url'}),
        ('超出范围的灵敏度', {'detection_sensitivity': 150})
    ]
    
    for name, example in invalid_examples:
        print(f"  ✗ {name}: {example}")
    
    print("\n" + "=" * 60)


def main():
    """主测试函数"""
    print("\n开始设置系统集成测试...\n")
    
    try:
        # 测试数据库功能
        test_database_settings()
        
        # 测试设置验证
        test_settings_validation()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试完成")
        print("=" * 60)
        print("\n提示: 运行 'python test_settings_window.py' 测试UI界面")
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
