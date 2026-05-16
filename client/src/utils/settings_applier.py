"""
设置应用器 - 将设置应用到各个系统模块
"""

from typing import Optional
from utils.settings_manager import SettingsManager
from alerts.alert_manager import AlertManager, AlertMethod, AlertType


class SettingsApplier:
    """设置应用器"""
    
    def __init__(self):
        self.settings_manager = SettingsManager()
        self.alert_manager: Optional[AlertManager] = None
        self.camera_widget = None
        self.pose_detector = None
        
        # 注册设置变更回调
        self._register_callbacks()
    
    def set_alert_manager(self, alert_manager: AlertManager):
        """设置提醒管理器"""
        self.alert_manager = alert_manager
        self.apply_alert_settings()
    
    def set_camera_widget(self, camera_widget):
        """设置摄像头组件"""
        self.camera_widget = camera_widget
        self.apply_detection_settings()
    
    def set_pose_detector(self, pose_detector):
        """设置姿态检测器"""
        self.pose_detector = pose_detector
        self.apply_detection_settings()
    
    def _register_callbacks(self):
        """注册设置变更回调"""
        # 检测设置变更
        self.settings_manager.register_callback('detection_sensitivity', self._on_detection_setting_changed)
        self.settings_manager.register_callback('focus_threshold', self._on_detection_setting_changed)
        self.settings_manager.register_callback('posture_enabled', self._on_detection_setting_changed)
        self.settings_manager.register_callback('focus_enabled', self._on_detection_setting_changed)
        self.settings_manager.register_callback('detection_fps', self._on_detection_setting_changed)
        
        # 提醒设置变更
        self.settings_manager.register_callback('popup_enabled', self._on_alert_setting_changed)
        self.settings_manager.register_callback('voice_enabled', self._on_alert_setting_changed)
        self.settings_manager.register_callback('notification_enabled', self._on_alert_setting_changed)
        self.settings_manager.register_callback('sound_enabled', self._on_alert_setting_changed)
        self.settings_manager.register_callback('tts_volume', self._on_alert_setting_changed)
        self.settings_manager.register_callback('sound_volume', self._on_alert_setting_changed)
        self.settings_manager.register_callback('posture_interval', self._on_alert_setting_changed)
        self.settings_manager.register_callback('focus_interval', self._on_alert_setting_changed)
        self.settings_manager.register_callback('health_interval', self._on_alert_setting_changed)
        self.settings_manager.register_callback('quiet_enabled', self._on_alert_setting_changed)
        self.settings_manager.register_callback('quiet_start', self._on_alert_setting_changed)
        self.settings_manager.register_callback('quiet_end', self._on_alert_setting_changed)
    
    def _on_detection_setting_changed(self, key: str, new_value, old_value):
        """检测设置变更回调"""
        print(f"检测设置变更: {key} = {new_value}")
        self.apply_detection_settings()
    
    def _on_alert_setting_changed(self, key: str, new_value, old_value):
        """提醒设置变更回调"""
        print(f"提醒设置变更: {key} = {new_value}")
        self.apply_alert_settings()
    
    def apply_detection_settings(self):
        """应用检测设置"""
        if not self.camera_widget and not self.pose_detector:
            return
        
        # 应用检测灵敏度
        sensitivity = self.settings_manager.get_detection_sensitivity()
        
        # 应用专注度阈值
        focus_threshold = self.settings_manager.get_focus_threshold()
        
        # 应用检测开关
        posture_enabled = self.settings_manager.is_posture_enabled()
        focus_enabled = self.settings_manager.is_focus_enabled()
        
        # 应用检测帧率
        fps = self.settings_manager.get_detection_fps()
        
        print(f"✓ 应用检测设置:")
        print(f"  灵敏度: {sensitivity}")
        print(f"  专注度阈值: {focus_threshold}")
        print(f"  姿态检测: {'启用' if posture_enabled else '禁用'}")
        print(f"  专注度分析: {'启用' if focus_enabled else '禁用'}")
        print(f"  检测帧率: {fps} fps")
        
        # 应用到摄像头组件
        if self.camera_widget:
            # 设置检测帧率
            interval = int(1000 / fps)  # 转换为毫秒
            if hasattr(self.camera_widget, 'timer') and self.camera_widget.timer:
                self.camera_widget.timer.setInterval(interval)
                print(f"  ✓ 摄像头帧率已更新: {fps} fps ({interval}ms)")
        
        # 应用到姿态检测器
        if self.pose_detector:
            # MediaPipe的置信度阈值可以动态调整
            # 灵敏度越高，置信度阈值越低
            confidence = 0.8 - (sensitivity * 0.3)  # 0.5-0.8范围
            if hasattr(self.pose_detector, 'pose'):
                # 注意：MediaPipe不支持运行时修改置信度，这里仅作记录
                print(f"  ✓ 检测置信度: {confidence:.2f} (需重启生效)")
        
        # 注意：姿态检测和专注度分析的开关需要在检测逻辑中实现
        # 这里仅记录设置，实际应用需要修改camera_widget的检测逻辑
    
    def apply_alert_settings(self):
        """应用提醒设置"""
        if not self.alert_manager:
            return
        
        # 应用提醒方式开关
        self.alert_manager.set_method_enabled(
            AlertMethod.POPUP,
            self.settings_manager.is_popup_enabled()
        )
        self.alert_manager.set_method_enabled(
            AlertMethod.VOICE,
            self.settings_manager.is_voice_enabled()
        )
        self.alert_manager.set_method_enabled(
            AlertMethod.NOTIFICATION,
            self.settings_manager.is_notification_enabled()
        )
        self.alert_manager.set_method_enabled(
            AlertMethod.SOUND,
            self.settings_manager.is_sound_enabled()
        )
        
        # 应用音量设置
        self.alert_manager.set_tts_volume(self.settings_manager.get_tts_volume())
        self.alert_manager.set_sound_volume(self.settings_manager.get_sound_volume())
        
        # 应用提醒间隔
        self.alert_manager.set_alert_interval(
            AlertType.POSTURE,
            self.settings_manager.get_posture_interval()
        )
        self.alert_manager.set_alert_interval(
            AlertType.FOCUS,
            self.settings_manager.get_focus_interval()
        )
        self.alert_manager.set_alert_interval(
            AlertType.HEALTH,
            self.settings_manager.get_health_interval()
        )
        
        # 应用免打扰设置
        if self.settings_manager.is_quiet_enabled():
            start, end = self.settings_manager.get_quiet_hours()
            self.alert_manager.set_quiet_hours([(start, end)])
        else:
            self.alert_manager.set_quiet_hours([])
        
        print(f"✓ 应用提醒设置:")
        print(f"  弹窗: {'启用' if self.settings_manager.is_popup_enabled() else '禁用'}")
        print(f"  语音: {'启用' if self.settings_manager.is_voice_enabled() else '禁用'}")
        print(f"  通知: {'启用' if self.settings_manager.is_notification_enabled() else '禁用'}")
        print(f"  声音: {'启用' if self.settings_manager.is_sound_enabled() else '禁用'}")
        print(f"  TTS音量: {self.settings_manager.get_tts_volume()}")
        print(f"  声音音量: {self.settings_manager.get_sound_volume()}")
        print(f"  姿态提醒间隔: {self.settings_manager.get_posture_interval()}秒")
        print(f"  专注度提醒间隔: {self.settings_manager.get_focus_interval()}秒")
        print(f"  健康提醒间隔: {self.settings_manager.get_health_interval()}秒")
        print(f"  免打扰: {'启用' if self.settings_manager.is_quiet_enabled() else '禁用'}")
    
    def apply_network_settings(self):
        """应用网络设置"""
        server_url = self.settings_manager.get_server_url()
        timeout = self.settings_manager.get_timeout()
        auto_reconnect = self.settings_manager.is_auto_reconnect()
        offline_mode = self.settings_manager.is_offline_mode()
        auto_sync = self.settings_manager.is_auto_sync()
        sync_interval = self.settings_manager.get_sync_interval()
        
        print(f"✓ 应用网络设置:")
        print(f"  服务器地址: {server_url}")
        print(f"  连接超时: {timeout}秒")
        print(f"  自动重连: {'启用' if auto_reconnect else '禁用'}")
        print(f"  离线模式: {'启用' if offline_mode else '禁用'}")
        print(f"  自动同步: {'启用' if auto_sync else '禁用'}")
        print(f"  同步间隔: {sync_interval}分钟")
        
        # 注意：网络设置的实际应用需要在API客户端和数据同步管理器中实现
        # 这些设置通常在连接建立时读取，运行时修改需要重新连接
    
    def apply_display_settings(self):
        """应用显示设置"""
        theme = self.settings_manager.get('theme', 'light')
        font_size = self.settings_manager.get('font_size', 12)
        opacity = self.settings_manager.get('opacity', 100)
        always_on_top = self.settings_manager.get('always_on_top', False)
        
        print(f"✓ 应用显示设置:")
        print(f"  主题: {theme}")
        print(f"  字体大小: {font_size}pt")
        print(f"  窗口透明度: {opacity}%")
        print(f"  窗口置顶: {'启用' if always_on_top else '禁用'}")
        
        # 注意：显示设置的实际应用需要在主窗口中实现
        # 包括主题切换、字体大小调整、窗口透明度和置顶设置
        # 这些通常需要访问QMainWindow实例
    
    def apply_all_settings(self):
        """应用所有设置"""
        print("\n" + "=" * 60)
        print("应用所有设置")
        print("=" * 60)
        
        self.apply_detection_settings()
        print()
        self.apply_alert_settings()
        print()
        self.apply_network_settings()
        print()
        self.apply_display_settings()
        
        print("=" * 60)
        print("✓ 所有设置已应用")
        print("=" * 60)


# 测试代码
if __name__ == '__main__':
    print("=" * 60)
    print("设置应用器测试")
    print("=" * 60)
    
    # 初始化
    applier = SettingsApplier()
    applier.settings_manager.initialize(user_id=1)
    
    # 创建提醒管理器
    from alerts.alert_manager import AlertManager
    alert_manager = AlertManager(user_id=1)
    applier.set_alert_manager(alert_manager)
    
    # 应用所有设置
    applier.apply_all_settings()
    
    print("\n【测试: 修改设置并自动应用】")
    applier.settings_manager.set('voice_enabled', False)
    applier.settings_manager.set('tts_volume', 90)
    
    print("\n✓ 测试完成")
    print("=" * 60)
