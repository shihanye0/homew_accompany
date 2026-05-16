"""
提醒管理器 - 统一管理所有提醒方式
"""

import time
import logging
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from enum import Enum

from .tts_engine import TTSEngine
from .sound_player import SoundPlayer
from .notification_manager import NotificationManager


class AlertType(Enum):
    """提醒类型"""
    POSTURE = "posture"      # 姿态提醒
    FOCUS = "focus"          # 专注度提醒
    HEALTH = "health"        # 健康提醒
    SYSTEM = "system"        # 系统提醒


class AlertPriority(Enum):
    """提醒优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class AlertMethod(Enum):
    """提醒方式"""
    POPUP = "popup"              # 弹窗
    VOICE = "voice"              # 语音
    NOTIFICATION = "notification"  # 系统通知
    SOUND = "sound"              # 声音


class AlertManager:
    """提醒管理器"""
    
    def __init__(self, user_id: int):
        """
        初始化提醒管理器
        
        Args:
            user_id: 用户ID
        """
        self.user_id = user_id
        
        # 初始化各个提醒模块
        self.tts = TTSEngine()
        self.sound_player = SoundPlayer()
        self.notifier = NotificationManager()
        
        # 提醒配置
        self.enabled_methods = {
            AlertMethod.POPUP: True,
            AlertMethod.VOICE: True,
            AlertMethod.NOTIFICATION: True,
            AlertMethod.SOUND: True
        }
        
        # 提醒频率控制（秒）
        self.alert_intervals = {
            AlertType.POSTURE: 300,    # 5分钟
            AlertType.FOCUS: 600,      # 10分钟
            AlertType.HEALTH: 1800,    # 30分钟
            AlertType.SYSTEM: 0        # 不限制
        }
        
        # 最后提醒时间记录
        self.last_alert_time: Dict[AlertType, datetime] = {}
        
        # 提醒历史（内存中保存最近100条）
        self.alert_history: List[Dict] = []
        self.max_history = 100
        
        # 免打扰时段（小时）
        self.quiet_hours = []  # 例如: [(22, 7)] 表示22:00-7:00免打扰
        
        logging.info(f"提醒管理器初始化完成 (用户ID: {user_id})")
    
    def send_alert(self, alert_type: AlertType, content: str,
                   priority: AlertPriority = AlertPriority.MEDIUM,
                   methods: Optional[List[AlertMethod]] = None,
                   force: bool = False) -> bool:
        """
        发送提醒
        
        Args:
            alert_type: 提醒类型
            content: 提醒内容
            priority: 优先级
            methods: 使用的提醒方式列表，None表示使用所有启用的方式
            force: 是否强制发送（忽略频率限制）
            
        Returns:
            是否成功发送
        """
        # 检查是否在免打扰时段
        if self._is_quiet_time() and not force:
            logging.info("当前处于免打扰时段，跳过提醒")
            return False
        
        # 检查提醒频率
        if not force and not self._check_alert_frequency(alert_type):
            logging.info(f"提醒频率限制，跳过 {alert_type.value} 提醒")
            return False
        
        # 确定使用的提醒方式
        if methods is None:
            methods = [m for m, enabled in self.enabled_methods.items() if enabled]
        
        # 发送提醒
        success = False
        for method in methods:
            if self._send_by_method(method, alert_type, content, priority):
                success = True
        
        # 记录提醒历史
        if success:
            self._record_alert(alert_type, content, priority, methods)
            self.last_alert_time[alert_type] = datetime.now()
        
        return success
    
    def _send_by_method(self, method: AlertMethod, alert_type: AlertType,
                       content: str, priority: AlertPriority) -> bool:
        """
        通过指定方式发送提醒
        
        Args:
            method: 提醒方式
            alert_type: 提醒类型
            content: 提醒内容
            priority: 优先级
            
        Returns:
            是否成功
        """
        try:
            if method == AlertMethod.VOICE:
                # 语音提醒
                if self.tts.is_available():
                    self.tts.speak(content, async_mode=True)
                    return True
                    
            elif method == AlertMethod.SOUND:
                # 声音提醒
                if self.sound_player.is_available():
                    sound_name = self._get_sound_name(priority)
                    self.sound_player.play(sound_name)
                    return True
                    
            elif method == AlertMethod.NOTIFICATION:
                # 系统通知
                if self.notifier.is_available():
                    title = self._get_alert_title(alert_type)
                    self.notifier.notify(title, content)
                    return True
                    
            elif method == AlertMethod.POPUP:
                # 弹窗提醒（由UI层处理）
                logging.info(f"弹窗提醒: {content}")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"发送提醒失败 ({method.value}): {e}")
            return False
    
    def _check_alert_frequency(self, alert_type: AlertType) -> bool:
        """
        检查提醒频率
        
        Args:
            alert_type: 提醒类型
            
        Returns:
            是否可以发送
        """
        interval = self.alert_intervals.get(alert_type, 0)
        if interval == 0:
            return True  # 不限制
        
        last_time = self.last_alert_time.get(alert_type)
        if last_time is None:
            return True  # 首次提醒
        
        elapsed = (datetime.now() - last_time).total_seconds()
        return elapsed >= interval
    
    def _is_quiet_time(self) -> bool:
        """检查是否在免打扰时段"""
        if not self.quiet_hours:
            return False
        
        current_hour = datetime.now().hour
        
        for start_hour, end_hour in self.quiet_hours:
            if start_hour < end_hour:
                # 同一天内的时段，如 (9, 17)
                if start_hour <= current_hour < end_hour:
                    return True
            else:
                # 跨天的时段，如 (22, 7)
                if current_hour >= start_hour or current_hour < end_hour:
                    return True
        
        return False
    
    def _get_sound_name(self, priority: AlertPriority) -> str:
        """根据优先级获取声音名称"""
        sound_map = {
            AlertPriority.HIGH: 'high',
            AlertPriority.MEDIUM: 'medium',
            AlertPriority.LOW: 'low'
        }
        return sound_map.get(priority, 'medium')
    
    def _get_alert_title(self, alert_type: AlertType) -> str:
        """根据提醒类型获取标题"""
        title_map = {
            AlertType.POSTURE: '姿态提醒',
            AlertType.FOCUS: '专注度提醒',
            AlertType.HEALTH: '健康提醒',
            AlertType.SYSTEM: '系统提醒'
        }
        return title_map.get(alert_type, '提醒')
    
    def _record_alert(self, alert_type: AlertType, content: str,
                     priority: AlertPriority, methods: List[AlertMethod]):
        """记录提醒历史"""
        record = {
            'user_id': self.user_id,
            'alert_type': alert_type.value,
            'content': content,
            'priority': priority.value,
            'methods': [m.value for m in methods],
            'timestamp': datetime.now().isoformat(),
            'is_read': False
        }
        
        self.alert_history.append(record)
        
        # 限制历史记录数量
        if len(self.alert_history) > self.max_history:
            self.alert_history = self.alert_history[-self.max_history:]
    
    # 配置方法
    
    def set_method_enabled(self, method: AlertMethod, enabled: bool):
        """设置提醒方式是否启用"""
        self.enabled_methods[method] = enabled
        logging.info(f"提醒方式 {method.value} {'启用' if enabled else '禁用'}")
    
    def set_alert_interval(self, alert_type: AlertType, interval: int):
        """设置提醒间隔（秒）"""
        self.alert_intervals[alert_type] = max(0, interval)
        logging.info(f"设置 {alert_type.value} 提醒间隔: {interval}秒")
    
    def set_quiet_hours(self, hours: List[tuple]):
        """
        设置免打扰时段
        
        Args:
            hours: 时段列表，如 [(22, 7), (12, 13)]
        """
        self.quiet_hours = hours
        logging.info(f"设置免打扰时段: {hours}")
    
    def set_tts_volume(self, volume: float):
        """设置TTS音量（0.0-1.0）"""
        self.tts.set_volume(volume)
    
    def set_sound_volume(self, volume: float):
        """设置声音音量（0.0-1.0）"""
        self.sound_player.set_volume(volume)
    
    # 查询方法
    
    def get_alert_history(self, limit: int = 50) -> List[Dict]:
        """获取提醒历史"""
        return self.alert_history[-limit:]
    
    def get_unread_count(self) -> int:
        """获取未读提醒数量"""
        return sum(1 for alert in self.alert_history if not alert['is_read'])
    
    def mark_as_read(self, index: int):
        """标记提醒为已读"""
        if 0 <= index < len(self.alert_history):
            self.alert_history[index]['is_read'] = True
    
    def mark_all_as_read(self):
        """标记所有提醒为已读"""
        for alert in self.alert_history:
            alert['is_read'] = False
    
    def clear_history(self):
        """清空提醒历史"""
        self.alert_history.clear()
        logging.info("提醒历史已清空")
    
    # 便捷方法
    
    def alert_posture(self, posture_type: str, priority: AlertPriority = AlertPriority.MEDIUM):
        """发送姿态提醒"""
        messages = {
            'head_down': '检测到低头，请抬起头部保持正确坐姿',
            'laying': '检测到趴桌，请坐直身体',
            'looking_around': '检测到东张西望，请集中注意力',
            'leaving': '检测到离开座位',
            'phone': '检测到使用手机，请专心学习'
        }
        
        content = messages.get(posture_type, '请保持良好的学习姿态')
        return self.send_alert(AlertType.POSTURE, content, priority)
    
    def alert_focus(self, focus_score: float):
        """发送专注度提醒"""
        if focus_score < 50:
            content = f"当前专注度较低（{focus_score:.1f}%），请调整状态"
            priority = AlertPriority.HIGH
        elif focus_score < 70:
            content = f"当前专注度一般（{focus_score:.1f}%），继续加油"
            priority = AlertPriority.MEDIUM
        else:
            return False  # 专注度良好，不提醒
        
        return self.send_alert(AlertType.FOCUS, content, priority)
    
    def alert_health(self, message: str):
        """发送健康提醒"""
        return self.send_alert(AlertType.HEALTH, message, AlertPriority.MEDIUM)
    
    def alert_system(self, message: str, priority: AlertPriority = AlertPriority.LOW):
        """发送系统提醒"""
        return self.send_alert(AlertType.SYSTEM, message, priority, force=True)


# 测试代码
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    print("=" * 60)
    print("提醒管理器测试")
    print("=" * 60)
    
    # 创建提醒管理器
    manager = AlertManager(user_id=1)
    
    print("\n【测试1: 姿态提醒】")
    manager.alert_posture('head_down', AlertPriority.HIGH)
    
    time.sleep(2)
    
    print("\n【测试2: 专注度提醒】")
    manager.alert_focus(45.5)
    
    time.sleep(2)
    
    print("\n【测试3: 健康提醒】")
    manager.alert_health("已学习1小时，建议休息5分钟")
    
    time.sleep(2)
    
    print("\n【测试4: 系统提醒】")
    manager.alert_system("数据同步完成", AlertPriority.LOW)
    
    time.sleep(2)
    
    print("\n【测试5: 提醒历史】")
    history = manager.get_alert_history()
    print(f"提醒历史数量: {len(history)}")
    print(f"未读提醒数量: {manager.get_unread_count()}")
    
    print("\n✓ 所有测试完成")
    print("=" * 60)
