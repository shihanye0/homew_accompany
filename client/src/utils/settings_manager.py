"""
设置管理器 - 统一管理和应用系统设置
"""

from typing import Optional, Dict, Any, Callable
from data.local_db import LocalDatabase


class SettingsManager:
    """设置管理器 - 单例模式"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.user_id: Optional[int] = None
        self.settings: Dict[str, Any] = {}
        self.callbacks: Dict[str, list] = {}  # 设置变更回调
        
        # 默认设置
        self._default_settings = self._get_default_settings()
    
    def initialize(self, user_id: int):
        """
        初始化设置管理器
        
        Args:
            user_id: 用户ID
        """
        self.user_id = user_id
        self.load_settings()
    
    def load_settings(self) -> bool:
        """
        从数据库加载设置
        
        Returns:
            是否成功
        """
        if not self.user_id:
            return False
        
        try:
            db = LocalDatabase()
            settings = db.get_user_settings(self.user_id)
            db.close()
            
            if settings:
                self.settings = settings
            else:
                # 使用默认设置
                self.settings = self._default_settings.copy()
                self.save_settings()
            
            return True
        except Exception as e:
            print(f"加载设置失败: {e}")
            self.settings = self._default_settings.copy()
            return False
    
    def save_settings(self) -> bool:
        """
        保存设置到数据库
        
        Returns:
            是否成功
        """
        if not self.user_id:
            return False
        
        try:
            db = LocalDatabase()
            success = db.save_user_settings(self.user_id, self.settings)
            db.close()
            return success
        except Exception as e:
            print(f"保存设置失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取设置值
        
        Args:
            key: 设置键
            default: 默认值
            
        Returns:
            设置值
        """
        return self.settings.get(key, default)
    
    def set(self, key: str, value: Any, save: bool = True, notify: bool = True):
        """
        设置值
        
        Args:
            key: 设置键
            value: 设置值
            save: 是否立即保存
            notify: 是否通知回调
        """
        old_value = self.settings.get(key)
        self.settings[key] = value
        
        if save:
            self.save_settings()
        
        if notify and old_value != value:
            self._notify_callbacks(key, value, old_value)
    
    def update(self, settings: Dict[str, Any], save: bool = True, notify: bool = True):
        """
        批量更新设置
        
        Args:
            settings: 设置字典
            save: 是否立即保存
            notify: 是否通知回调
        """
        changed_keys = []
        
        for key, value in settings.items():
            old_value = self.settings.get(key)
            self.settings[key] = value
            
            if old_value != value:
                changed_keys.append((key, value, old_value))
        
        if save:
            self.save_settings()
        
        if notify:
            for key, value, old_value in changed_keys:
                self._notify_callbacks(key, value, old_value)
    
    def register_callback(self, key: str, callback: Callable):
        """
        注册设置变更回调
        
        Args:
            key: 设置键，使用 '*' 监听所有变更
            callback: 回调函数 callback(key, new_value, old_value)
        """
        if key not in self.callbacks:
            self.callbacks[key] = []
        self.callbacks[key].append(callback)
    
    def unregister_callback(self, key: str, callback: Callable):
        """
        取消注册回调
        
        Args:
            key: 设置键
            callback: 回调函数
        """
        if key in self.callbacks and callback in self.callbacks[key]:
            self.callbacks[key].remove(callback)
    
    def _notify_callbacks(self, key: str, new_value: Any, old_value: Any):
        """
        通知回调函数
        
        Args:
            key: 设置键
            new_value: 新值
            old_value: 旧值
        """
        # 通知特定键的回调
        if key in self.callbacks:
            for callback in self.callbacks[key]:
                try:
                    callback(key, new_value, old_value)
                except Exception as e:
                    print(f"回调执行失败: {e}")
        
        # 通知通配符回调
        if '*' in self.callbacks:
            for callback in self.callbacks['*']:
                try:
                    callback(key, new_value, old_value)
                except Exception as e:
                    print(f"回调执行失败: {e}")
    
    def _get_default_settings(self) -> Dict[str, Any]:
        """获取默认设置"""
        return {
            # 检测设置
            'camera_index': 0,
            'detection_sensitivity': 50,
            'focus_threshold': 70,
            'head_down_threshold': 50,
            'laying_threshold': 50,
            'looking_threshold': 50,
            'posture_enabled': True,
            'focus_enabled': True,
            'object_enabled': False,
            'detection_fps': 15,
            
            # 提醒设置
            'popup_enabled': True,
            'voice_enabled': True,
            'notification_enabled': True,
            'sound_enabled': True,
            'tts_volume': 80,
            'sound_volume': 50,
            'posture_interval': 300,
            'focus_interval': 600,
            'health_interval': 1800,
            'quiet_enabled': False,
            'quiet_start': 22,
            'quiet_end': 7,
            
            # 网络设置
            'server_url': 'http://localhost:8000',
            'timeout': 30,
            'auto_reconnect': True,
            'offline_mode': False,
            'auto_sync': True,
            'sync_interval': 5,
            
            # 显示设置
            'theme': 'light',
            'font_size': 12,
            'opacity': 100,
            'always_on_top': False,
            'language': 'zh_CN'
        }
    
    def reset_to_defaults(self):
        """重置为默认设置"""
        self.settings = self._default_settings.copy()
        self.save_settings()
        
        # 通知所有回调
        for key, value in self.settings.items():
            self._notify_callbacks(key, value, None)
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有设置"""
        return self.settings.copy()
    
    # 便捷方法 - 检测设置
    
    def get_camera_index(self) -> int:
        """获取摄像头索引"""
        return self.get('camera_index', 0)
    
    def get_detection_sensitivity(self) -> float:
        """获取检测灵敏度 (0-100)"""
        return self.get('detection_sensitivity', 50) / 100.0
    
    def get_focus_threshold(self) -> float:
        """获取专注度阈值 (0-100)"""
        return self.get('focus_threshold', 70)
    
    def is_posture_enabled(self) -> bool:
        """姿态检测是否启用"""
        return self.get('posture_enabled', True)
    
    def is_focus_enabled(self) -> bool:
        """专注度分析是否启用"""
        return self.get('focus_enabled', True)
    
    def get_detection_fps(self) -> int:
        """获取检测帧率"""
        return self.get('detection_fps', 15)
    
    # 便捷方法 - 提醒设置
    
    def is_popup_enabled(self) -> bool:
        """弹窗提醒是否启用"""
        return self.get('popup_enabled', True)
    
    def is_voice_enabled(self) -> bool:
        """语音提醒是否启用"""
        return self.get('voice_enabled', True)
    
    def is_notification_enabled(self) -> bool:
        """系统通知是否启用"""
        return self.get('notification_enabled', True)
    
    def is_sound_enabled(self) -> bool:
        """声音提醒是否启用"""
        return self.get('sound_enabled', True)
    
    def get_tts_volume(self) -> float:
        """获取TTS音量 (0-1)"""
        return self.get('tts_volume', 80) / 100.0
    
    def get_sound_volume(self) -> float:
        """获取声音音量 (0-1)"""
        return self.get('sound_volume', 50) / 100.0
    
    def get_posture_interval(self) -> int:
        """获取姿态提醒间隔（秒）"""
        return self.get('posture_interval', 300)
    
    def get_focus_interval(self) -> int:
        """获取专注度提醒间隔（秒）"""
        return self.get('focus_interval', 600)
    
    def get_health_interval(self) -> int:
        """获取健康提醒间隔（秒）"""
        return self.get('health_interval', 1800)
    
    def is_quiet_enabled(self) -> bool:
        """免打扰是否启用"""
        return self.get('quiet_enabled', False)
    
    def get_quiet_hours(self) -> tuple:
        """获取免打扰时段"""
        start = self.get('quiet_start', 22)
        end = self.get('quiet_end', 7)
        return (start, end)
    
    # 便捷方法 - 网络设置
    
    def get_server_url(self) -> str:
        """获取服务器地址"""
        return self.get('server_url', 'http://localhost:8000')
    
    def get_timeout(self) -> int:
        """获取连接超时（秒）"""
        return self.get('timeout', 30)
    
    def is_auto_reconnect(self) -> bool:
        """自动重连是否启用"""
        return self.get('auto_reconnect', True)
    
    def is_offline_mode(self) -> bool:
        """离线模式是否启用"""
        return self.get('offline_mode', False)
    
    def is_auto_sync(self) -> bool:
        """自动同步是否启用"""
        return self.get('auto_sync', True)
    
    def get_sync_interval(self) -> int:
        """获取同步间隔（分钟）"""
        return self.get('sync_interval', 5)


# 全局单例
settings_manager = SettingsManager()


# 测试代码
if __name__ == '__main__':
    print("=" * 60)
    print("设置管理器测试")
    print("=" * 60)
    
    # 初始化
    manager = SettingsManager()
    manager.initialize(user_id=1)
    
    print("\n【测试1: 获取设置】")
    print(f"摄像头索引: {manager.get_camera_index()}")
    print(f"检测灵敏度: {manager.get_detection_sensitivity()}")
    print(f"专注度阈值: {manager.get_focus_threshold()}")
    print(f"语音提醒: {'启用' if manager.is_voice_enabled() else '禁用'}")
    
    print("\n【测试2: 修改设置】")
    manager.set('detection_sensitivity', 60)
    print(f"检测灵敏度: {manager.get_detection_sensitivity()}")
    
    print("\n【测试3: 回调机制】")
    def on_setting_changed(key, new_value, old_value):
        print(f"  设置变更: {key} = {new_value} (旧值: {old_value})")
    
    manager.register_callback('focus_threshold', on_setting_changed)
    manager.set('focus_threshold', 75)
    
    print("\n【测试4: 批量更新】")
    manager.update({
        'voice_enabled': False,
        'tts_volume': 90
    })
    
    print(f"语音提醒: {'启用' if manager.is_voice_enabled() else '禁用'}")
    print(f"TTS音量: {manager.get_tts_volume()}")
    
    print("\n✓ 所有测试完成")
    print("=" * 60)
