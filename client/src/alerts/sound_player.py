"""
声音播放器
"""

import os
import logging
from typing import Optional

try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    logging.warning("pygame未安装，声音提醒功能不可用")


class SoundPlayer:
    """声音播放器"""
    
    def __init__(self, sounds_dir: Optional[str] = None):
        """
        初始化声音播放器
        
        Args:
            sounds_dir: 声音文件目录，默认为client/assets/sounds
        """
        self.enabled = PYGAME_AVAILABLE
        self.volume = 0.5
        self.sounds = {}
        
        # 设置声音文件目录
        if sounds_dir is None:
            # 默认目录：client/assets/sounds
            current_dir = os.path.dirname(os.path.abspath(__file__))
            client_dir = os.path.dirname(os.path.dirname(current_dir))
            sounds_dir = os.path.join(client_dir, 'assets', 'sounds')
        
        self.sounds_dir = sounds_dir
        
        if self.enabled:
            self._load_sounds()
    
    def _load_sounds(self):
        """加载声音文件"""
        # 确保目录存在
        if not os.path.exists(self.sounds_dir):
            try:
                os.makedirs(self.sounds_dir)
                logging.info(f"创建声音目录: {self.sounds_dir}")
            except Exception as e:
                logging.error(f"创建声音目录失败: {e}")
                return
        
        # 定义声音文件映射
        sound_files = {
            'high': 'alert_high.wav',
            'medium': 'alert_medium.wav',
            'low': 'alert_low.wav',
            'success': 'success.wav',
            'error': 'error.wav'
        }
        
        # 加载声音文件
        for name, filename in sound_files.items():
            filepath = os.path.join(self.sounds_dir, filename)
            if os.path.exists(filepath):
                try:
                    self.sounds[name] = pygame.mixer.Sound(filepath)
                    logging.info(f"加载声音: {name} -> {filename}")
                except Exception as e:
                    logging.error(f"加载声音失败 {filename}: {e}")
            else:
                logging.warning(f"声音文件不存在: {filepath}")
    
    def play(self, sound_name: str = 'medium', volume: Optional[float] = None):
        """
        播放声音
        
        Args:
            sound_name: 声音名称 (high/medium/low/success/error)
            volume: 音量（0.0-1.0），None表示使用默认音量
        """
        if not self.enabled:
            return
        
        try:
            # 获取声音对象
            sound = self.sounds.get(sound_name)
            if sound is None:
                logging.warning(f"声音不存在: {sound_name}")
                return
            
            # 设置音量
            if volume is not None:
                sound.set_volume(max(0.0, min(1.0, volume)))
            else:
                sound.set_volume(self.volume)
            
            # 播放声音
            sound.play()
            
        except Exception as e:
            logging.error(f"播放声音失败: {e}")
    
    def play_file(self, filepath: str, volume: Optional[float] = None):
        """
        播放指定的声音文件
        
        Args:
            filepath: 声音文件路径
            volume: 音量（0.0-1.0）
        """
        if not self.enabled:
            return
        
        try:
            if not os.path.exists(filepath):
                logging.error(f"声音文件不存在: {filepath}")
                return
            
            sound = pygame.mixer.Sound(filepath)
            
            if volume is not None:
                sound.set_volume(max(0.0, min(1.0, volume)))
            else:
                sound.set_volume(self.volume)
            
            sound.play()
            
        except Exception as e:
            logging.error(f"播放声音文件失败: {e}")
    
    def stop(self):
        """停止所有声音"""
        if self.enabled:
            try:
                pygame.mixer.stop()
            except Exception as e:
                logging.error(f"停止声音失败: {e}")
    
    def set_volume(self, volume: float):
        """
        设置默认音量
        
        Args:
            volume: 音量（0.0-1.0）
        """
        self.volume = max(0.0, min(1.0, volume))
    
    def is_available(self) -> bool:
        """检查声音播放器是否可用"""
        return self.enabled
    
    def get_available_sounds(self) -> list:
        """获取可用声音列表"""
        return list(self.sounds.keys())


# 测试代码
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    print("=" * 60)
    print("声音播放器测试")
    print("=" * 60)
    
    # 创建声音播放器
    player = SoundPlayer()
    
    if player.is_available():
        print("✓ 声音播放器初始化成功")
        
        # 显示可用声音
        sounds = player.get_available_sounds()
        print(f"\n可用声音: {sounds}")
        
        # 测试播放
        if sounds:
            print("\n测试播放...")
            for sound in sounds:
                print(f"  播放: {sound}")
                player.play(sound)
                import time
                time.sleep(1)
            
            print("✓ 测试完成")
        else:
            print("⚠ 没有可用的声音文件")
            print(f"  请在以下目录添加声音文件: {player.sounds_dir}")
    else:
        print("✗ 声音播放器不可用")
        print("  请安装: pip install pygame")
    
    print("=" * 60)
