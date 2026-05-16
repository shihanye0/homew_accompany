"""
TTS文字转语音引擎
"""

import threading
from typing import Optional
import logging

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logging.warning("pyttsx3未安装，语音提醒功能不可用")


class TTSEngine:
    """文字转语音引擎"""

    def __init__(self):
        """初始化TTS引擎（懒加载，不阻塞）"""
        self.engine = None
        self.enabled = False
        self.volume = 0.8
        self.rate = 150
        self._initialized = False  # 懒加载标志

        # 不在这里初始化 pyttsx3，避免阻塞启动
        # pyttsx3.init() 在 Windows 上可能很慢

    def _ensure_init(self):
        """确保引擎已初始化（懒加载）"""
        if self._initialized:
            return True

        if not TTS_AVAILABLE:
            return False

        try:
            self._init_engine()
            self._initialized = True
            self.enabled = True
            return True
        except Exception as e:
            logging.error(f"TTS引擎初始化失败: {e}")
            self.enabled = False
            return False
    
    def _init_engine(self):
        """初始化pyttsx3引擎"""
        self.engine = pyttsx3.init()
        
        # 设置语速（每分钟词数）
        self.engine.setProperty('rate', self.rate)
        
        # 设置音量（0.0-1.0）
        self.engine.setProperty('volume', self.volume)
        
        # 尝试设置中文语音
        self._set_chinese_voice()
    
    def _set_chinese_voice(self):
        """设置中文语音"""
        try:
            voices = self.engine.getProperty('voices')
            
            # 优先查找中文语音
            for voice in voices:
                voice_name = voice.name.lower()
                # Windows中文语音通常包含这些关键词
                if any(keyword in voice_name for keyword in 
                      ['chinese', 'mandarin', 'huihui', 'yaoyao']):
                    self.engine.setProperty('voice', voice.id)
                    logging.info(f"使用中文语音: {voice.name}")
                    return
            
            # 如果没找到中文语音，使用默认语音
            logging.warning("未找到中文语音，使用默认语音")
            
        except Exception as e:
            logging.error(f"设置中文语音失败: {e}")
    
    def speak(self, text: str, async_mode: bool = True):
        """
        朗读文本

        Args:
            text: 要朗读的文本
            async_mode: 是否异步模式（不阻塞）
        """
        # 懒加载初始化
        if not self._ensure_init():
            return

        if not text:
            return

        try:
            if async_mode:
                # 异步模式：在新线程中朗读
                thread = threading.Thread(target=self._speak_with_new_engine, args=(text,))
                thread.daemon = True
                thread.start()
            else:
                # 同步模式：阻塞直到朗读完成
                self._speak_with_new_engine(text)

        except Exception as e:
            logging.error(f"语音朗读失败: {e}")
    
    def _speak_sync(self, text: str):
        """同步朗读（内部方法 - 已弃用，使用_speak_with_new_engine）"""
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logging.error(f"同步朗读失败: {e}")
    
    def _speak_with_new_engine(self, text: str):
        """
        使用新引擎实例朗读（避免状态问题）
        
        每次朗读都创建新的引擎实例，解决多线程环境下的状态问题
        """
        try:
            # 每次创建新的引擎实例
            engine = pyttsx3.init()
            
            # 设置语速和音量
            engine.setProperty('rate', self.rate)
            engine.setProperty('volume', self.volume)
            
            # 设置中文语音
            try:
                voices = engine.getProperty('voices')
                for voice in voices:
                    voice_name = voice.name.lower()
                    if any(keyword in voice_name for keyword in 
                          ['chinese', 'mandarin', 'huihui', 'yaoyao']):
                        engine.setProperty('voice', voice.id)
                        break
            except Exception as e:
                logging.warning(f"设置中文语音失败: {e}")
            
            # 朗读
            engine.say(text)
            engine.runAndWait()
            
            # 清理
            engine.stop()
            del engine
            
        except Exception as e:
            logging.error(f"朗读失败: {e}")
    
    def stop(self):
        """停止当前朗读"""
        if self.enabled and self.engine:
            try:
                self.engine.stop()
            except Exception as e:
                logging.error(f"停止朗读失败: {e}")
    
    def set_volume(self, volume: float):
        """
        设置音量
        
        Args:
            volume: 音量（0.0-1.0）
        """
        if not self.enabled:
            return
        
        try:
            self.volume = max(0.0, min(1.0, volume))
            self.engine.setProperty('volume', self.volume)
        except Exception as e:
            logging.error(f"设置音量失败: {e}")
    
    def set_rate(self, rate: int):
        """
        设置语速
        
        Args:
            rate: 语速（每分钟词数，通常100-200）
        """
        if not self.enabled:
            return
        
        try:
            self.rate = max(50, min(300, rate))
            self.engine.setProperty('rate', self.rate)
        except Exception as e:
            logging.error(f"设置语速失败: {e}")
    
    def is_available(self) -> bool:
        """检查TTS是否可用"""
        return self.enabled
    
    def get_voices(self) -> list:
        """获取可用语音列表"""
        if not self.enabled:
            return []
        
        try:
            voices = self.engine.getProperty('voices')
            return [{'id': v.id, 'name': v.name, 'languages': v.languages} 
                   for v in voices]
        except Exception as e:
            logging.error(f"获取语音列表失败: {e}")
            return []


# 测试代码
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    print("=" * 60)
    print("TTS引擎测试")
    print("=" * 60)
    
    # 创建TTS引擎
    tts = TTSEngine()
    
    if tts.is_available():
        print("✓ TTS引擎初始化成功")
        
        # 获取可用语音
        voices = tts.get_voices()
        print(f"\n可用语音数量: {len(voices)}")
        for i, voice in enumerate(voices[:5]):  # 只显示前5个
            print(f"  {i+1}. {voice['name']}")
        
        # 测试朗读
        print("\n测试朗读...")
        tts.speak("你好，这是语音提醒测试。请注意保持正确的坐姿。")
        
        print("\n等待朗读完成...")
        import time
        time.sleep(3)
        
        print("✓ 测试完成")
    else:
        print("✗ TTS引擎不可用")
        print("  请安装: pip install pyttsx3")
    
    print("=" * 60)
