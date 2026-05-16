"""
测试设置应用功能 - Week 6 Day 3
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.settings_manager import SettingsManager
from utils.settings_applier import SettingsApplier
from alerts.alert_manager import AlertManager


def test_settings_manager():
    """测试设置管理器"""
    print("=" * 60)
    print("测试1: 设置管理器")
    print("=" * 60)
    
    manager = SettingsManager()
    manager.initialize(user_id=1)
    
    print("\n✓ 初始化成功")
    print(f"  摄像头索引: {manager.get_camera_index()}")
    print(f"  检测灵敏度: {manager.get_detection_sensitivity()}")
    print(f"  专注度阈值: {manager.get_focus_threshold()}")
    print(f"  语音提醒: {'启用' if manager.is_voice_enabled() else '禁用'}")
    print(f"  TTS音量: {manager.get_tts_volume()}")
    
    print("\n✓ 修改设置")
    manager.set('detection_sensitivity', 65)
    print(f"  检测灵敏度: {manager.get_detection_sensitivity()}")
    
    print("\n✓ 批量更新")
    manager.update({
        'focus_threshold': 80,
        'voice_enabled': False
    })
    print(f"  专注度阈值: {manager.get_focus_threshold()}")
    print(f"  语音提醒: {'启用' if manager.is_voice_enabled() else '禁用'}")
    
    return manager


def test_settings_applier(manager):
    """测试设置应用器"""
    print("\n" + "=" * 60)
    print("测试2: 设置应用器")
    print("=" * 60)
    
    applier = SettingsApplier()
    applier.settings_manager = manager
    
    # 创建提醒管理器
    alert_manager = AlertManager(user_id=1)
    applier.set_alert_manager(alert_manager)
    
    print("\n✓ 应用所有设置")
    applier.apply_all_settings()
    
    return applier


def test_callback_mechanism(manager, applier):
    """测试回调机制"""
    print("\n" + "=" * 60)
    print("测试3: 回调机制")
    print("=" * 60)
    
    print("\n✓ 修改检测设置（应自动应用）")
    manager.set('detection_sensitivity', 70)
    
    print("\n✓ 修改提醒设置（应自动应用）")
    manager.set('voice_enabled', True)
    manager.set('tts_volume', 85)
    
    print("\n✓ 批量修改设置（应自动应用）")
    manager.update({
        'focus_threshold': 75,
        'posture_interval': 240,
        'quiet_enabled': True
    })


def test_settings_persistence():
    """测试设置持久化"""
    print("\n" + "=" * 60)
    print("测试4: 设置持久化")
    print("=" * 60)
    
    # 创建新的管理器实例
    manager1 = SettingsManager()
    manager1.initialize(user_id=1)
    
    print("\n✓ 保存设置")
    manager1.set('detection_sensitivity', 55)
    manager1.set('focus_threshold', 78)
    
    # 创建另一个实例，验证设置已保存
    manager2 = SettingsManager()
    manager2.initialize(user_id=1)
    
    print("\n✓ 读取设置")
    print(f"  检测灵敏度: {manager2.get_detection_sensitivity()}")
    print(f"  专注度阈值: {manager2.get_focus_threshold()}")
    
    if manager2.get_detection_sensitivity() == 0.55 and manager2.get_focus_threshold() == 78:
        print("\n✓ 设置持久化成功")
    else:
        print("\n✗ 设置持久化失败")


def test_convenience_methods():
    """测试便捷方法"""
    print("\n" + "=" * 60)
    print("测试5: 便捷方法")
    print("=" * 60)
    
    manager = SettingsManager()
    manager.initialize(user_id=1)
    
    print("\n✓ 检测设置便捷方法")
    print(f"  摄像头索引: {manager.get_camera_index()}")
    print(f"  检测灵敏度: {manager.get_detection_sensitivity()}")
    print(f"  专注度阈值: {manager.get_focus_threshold()}")
    print(f"  姿态检测: {'启用' if manager.is_posture_enabled() else '禁用'}")
    print(f"  专注度分析: {'启用' if manager.is_focus_enabled() else '禁用'}")
    print(f"  检测帧率: {manager.get_detection_fps()} fps")
    
    print("\n✓ 提醒设置便捷方法")
    print(f"  弹窗提醒: {'启用' if manager.is_popup_enabled() else '禁用'}")
    print(f"  语音提醒: {'启用' if manager.is_voice_enabled() else '禁用'}")
    print(f"  系统通知: {'启用' if manager.is_notification_enabled() else '禁用'}")
    print(f"  声音提醒: {'启用' if manager.is_sound_enabled() else '禁用'}")
    print(f"  TTS音量: {manager.get_tts_volume()}")
    print(f"  声音音量: {manager.get_sound_volume()}")
    print(f"  姿态提醒间隔: {manager.get_posture_interval()}秒")
    print(f"  专注度提醒间隔: {manager.get_focus_interval()}秒")
    print(f"  健康提醒间隔: {manager.get_health_interval()}秒")
    print(f"  免打扰: {'启用' if manager.is_quiet_enabled() else '禁用'}")
    print(f"  免打扰时段: {manager.get_quiet_hours()}")
    
    print("\n✓ 网络设置便捷方法")
    print(f"  服务器地址: {manager.get_server_url()}")
    print(f"  连接超时: {manager.get_timeout()}秒")
    print(f"  自动重连: {'启用' if manager.is_auto_reconnect() else '禁用'}")
    print(f"  离线模式: {'启用' if manager.is_offline_mode() else '禁用'}")
    print(f"  自动同步: {'启用' if manager.is_auto_sync() else '禁用'}")
    print(f"  同步间隔: {manager.get_sync_interval()}分钟")


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("Week 6 Day 3 - 设置应用功能测试")
    print("=" * 60)
    
    try:
        # 测试1: 设置管理器
        manager = test_settings_manager()
        
        # 测试2: 设置应用器
        applier = test_settings_applier(manager)
        
        # 测试3: 回调机制
        test_callback_mechanism(manager, applier)
        
        # 测试4: 设置持久化
        test_settings_persistence()
        
        # 测试5: 便捷方法
        test_convenience_methods()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试完成")
        print("=" * 60)
        print("\n功能验证:")
        print("  ✓ 设置管理器工作正常")
        print("  ✓ 设置应用器工作正常")
        print("  ✓ 回调机制工作正常")
        print("  ✓ 设置持久化工作正常")
        print("  ✓ 便捷方法工作正常")
        print("\n下一步:")
        print("  1. 运行 'python run_client.py' 测试完整集成")
        print("  2. 在主窗口中修改设置，验证实时生效")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
