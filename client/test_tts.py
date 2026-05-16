"""
测试TTS语音功能
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from alerts.tts_engine import TTSEngine
import time

def test_tts():
    """测试TTS功能"""
    print("=" * 60)
    print("TTS语音功能测试")
    print("=" * 60)
    
    # 创建TTS引擎
    tts = TTSEngine()
    
    # 检查是否可用
    if not tts.is_available():
        print("✗ TTS引擎不可用")
        print("  可能原因:")
        print("  1. pyttsx3未安装: pip install pyttsx3")
        print("  2. 系统不支持TTS")
        return False
    
    print("✓ TTS引擎初始化成功")
    
    # 获取可用语音
    voices = tts.get_voices()
    print(f"\n可用语音数量: {len(voices)}")
    if voices:
        print("前5个语音:")
        for i, voice in enumerate(voices[:5]):
            print(f"  {i+1}. {voice['name']}")
    
    # 测试朗读
    print("\n开始测试朗读...")
    print("测试文本: '你好，这是语音提醒测试。请注意保持正确的坐姿。'")
    
    tts.speak("你好，这是语音提醒测试。请注意保持正确的坐姿。", async_mode=False)
    
    print("✓ 朗读完成")
    
    # 测试音量调节
    print("\n测试音量调节...")
    tts.set_volume(0.5)
    tts.speak("音量已调整为50%", async_mode=False)
    
    # 恢复音量
    tts.set_volume(0.8)
    
    print("\n✓ 所有测试通过")
    print("=" * 60)
    return True


if __name__ == '__main__':
    success = test_tts()
    sys.exit(0 if success else 1)
