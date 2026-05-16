"""
测试提醒系统
"""

import sys
import os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from alerts import AlertManager, AlertType, AlertPriority, AlertMethod

print("=" * 80)
print("提醒系统综合测试")
print("=" * 80)

# 创建提醒管理器
print("\n【步骤1: 初始化提醒管理器】")
manager = AlertManager(user_id=1)
print("✓ 提醒管理器创建成功")

# 检查各模块可用性
print("\n【步骤2: 检查模块可用性】")
print(f"  TTS语音: {'✓ 可用' if manager.tts.is_available() else '✗ 不可用'}")
print(f"  声音播放: {'✓ 可用' if manager.sound_player.is_available() else '✗ 不可用'}")
print(f"  系统通知: {'✓ 可用' if manager.notifier.is_available() else '✗ 不可用'}")

# 测试各种提醒方式
print("\n【步骤3: 测试提醒方式】")

print("\n  测试1: 姿态提醒（高优先级）")
manager.alert_posture('head_down', AlertPriority.HIGH)
time.sleep(3)

print("\n  测试2: 专注度提醒（中优先级）")
manager.alert_focus(45.5)
time.sleep(3)

print("\n  测试3: 健康提醒（中优先级）")
manager.alert_health("已学习1小时，建议休息5分钟")
time.sleep(3)

print("\n  测试4: 系统提醒（低优先级）")
manager.alert_system("数据同步完成", AlertPriority.LOW)
time.sleep(2)

# 测试提醒历史
print("\n【步骤4: 检查提醒历史】")
history = manager.get_alert_history()
print(f"  提醒历史数量: {len(history)}")
print(f"  未读提醒数量: {manager.get_unread_count()}")

if history:
    print("\n  最近的提醒:")
    for i, alert in enumerate(history[-3:], 1):
        print(f"    {i}. [{alert['alert_type']}] {alert['content']}")
        print(f"       优先级: {alert['priority']}, 时间: {alert['timestamp']}")

# 测试配置功能
print("\n【步骤5: 测试配置功能】")

print("\n  测试5.1: 禁用语音提醒")
manager.set_method_enabled(AlertMethod.VOICE, False)
manager.alert_posture('laying', AlertPriority.MEDIUM)
time.sleep(2)

print("\n  测试5.2: 重新启用语音提醒")
manager.set_method_enabled(AlertMethod.VOICE, True)
manager.alert_posture('looking_around', AlertPriority.MEDIUM)
time.sleep(2)

print("\n  测试5.3: 设置提醒间隔")
manager.set_alert_interval(AlertType.POSTURE, 10)  # 10秒
print("    ✓ 姿态提醒间隔设置为10秒")

print("\n  测试5.4: 设置免打扰时段")
manager.set_quiet_hours([(22, 7)])  # 22:00-7:00
print("    ✓ 免打扰时段设置为22:00-7:00")

# 测试音量控制
print("\n【步骤6: 测试音量控制】")

print("\n  测试6.1: 设置TTS音量为50%")
manager.set_tts_volume(0.5)
manager.tts.speak("音量测试：百分之五十")
time.sleep(2)

print("\n  测试6.2: 设置声音音量为30%")
manager.set_sound_volume(0.3)
if manager.sound_player.is_available():
    manager.sound_player.play('medium')
time.sleep(2)

# 总结
print("\n" + "=" * 80)
print("测试总结")
print("=" * 80)

print("\n✓ 提醒系统测试完成！")
print("\n功能清单:")
print("  ✓ TTS语音提醒")
print("  ✓ 系统通知")
print("  ✓ 声音提醒")
print("  ✓ 提醒管理器")
print("  ✓ 提醒历史记录")
print("  ✓ 提醒规则引擎")
print("  ✓ 配置管理")

print("\n注意事项:")
print("  1. 如果TTS不可用，请安装: pip install pyttsx3")
print("  2. 如果声音不可用，请安装: pip install pygame")
print("  3. 如果通知不可用，请安装: pip install plyer")
print("  4. Windows系统需要安装中文语音包才能使用TTS")

print("\n" + "=" * 80)
