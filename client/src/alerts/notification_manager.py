"""
系统通知管理器
"""

import logging
from typing import Optional

try:
    from plyer import notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False
    logging.warning("plyer未安装，系统通知功能不可用")


class NotificationManager:
    """系统通知管理器"""
    
    def __init__(self, app_name: str = "作业陪伴系统"):
        """
        初始化通知管理器
        
        Args:
            app_name: 应用名称
        """
        self.app_name = app_name
        self.enabled = PLYER_AVAILABLE
        self.default_timeout = 5  # 默认显示时间（秒）
    
    def notify(self, title: str, message: str, 
               timeout: Optional[int] = None,
               app_icon: Optional[str] = None):
        """
        发送系统通知
        
        Args:
            title: 通知标题
            message: 通知内容
            timeout: 显示时间（秒），None表示使用默认值
            app_icon: 应用图标路径
        """
        if not self.enabled:
            logging.warning("系统通知不可用")
            return
        
        try:
            notification.notify(
                title=title,
                message=message,
                app_name=self.app_name,
                timeout=timeout or self.default_timeout,
                app_icon=app_icon
            )
            logging.info(f"发送通知: {title}")
            
        except Exception as e:
            logging.error(f"发送通知失败: {e}")
    
    def notify_posture_alert(self, posture_type: str):
        """
        发送姿态提醒通知
        
        Args:
            posture_type: 姿态类型（head_down/laying/looking_around等）
        """
        posture_messages = {
            'head_down': ('姿态提醒', '检测到低头，请抬起头部保持正确坐姿'),
            'laying': ('姿态提醒', '检测到趴桌，请坐直身体'),
            'looking_around': ('专注提醒', '检测到东张西望，请集中注意力'),
            'leaving': ('离开提醒', '检测到离开座位'),
            'phone': ('专注提醒', '检测到使用手机，请专心学习')
        }
        
        title, message = posture_messages.get(
            posture_type, 
            ('提醒', '请保持良好的学习状态')
        )
        
        self.notify(title, message)
    
    def notify_focus_alert(self, focus_score: float):
        """
        发送专注度提醒通知
        
        Args:
            focus_score: 专注度分数（0-100）
        """
        if focus_score < 50:
            title = "专注度警告"
            message = f"当前专注度较低（{focus_score:.1f}%），请调整状态"
        elif focus_score < 70:
            title = "专注度提醒"
            message = f"当前专注度一般（{focus_score:.1f}%），继续加油"
        else:
            return  # 专注度良好，不发送通知
        
        self.notify(title, message)
    
    def notify_session_complete(self, duration: int, focus_score: float):
        """
        发送学习会话完成通知
        
        Args:
            duration: 学习时长（秒）
            focus_score: 平均专注度
        """
        hours = duration // 3600
        minutes = (duration % 3600) // 60
        
        if hours > 0:
            duration_str = f"{hours}小时{minutes}分钟"
        else:
            duration_str = f"{minutes}分钟"
        
        title = "学习会话完成"
        message = f"本次学习{duration_str}，平均专注度{focus_score:.1f}%"
        
        self.notify(title, message, timeout=10)
    
    def notify_achievement(self, achievement_name: str):
        """
        发送成就通知
        
        Args:
            achievement_name: 成就名称
        """
        title = "🎉 获得成就"
        message = f"恭喜你获得成就：{achievement_name}"
        
        self.notify(title, message, timeout=8)
    
    def set_timeout(self, timeout: int):
        """
        设置默认显示时间
        
        Args:
            timeout: 显示时间（秒）
        """
        self.default_timeout = max(1, min(30, timeout))
    
    def is_available(self) -> bool:
        """检查通知功能是否可用"""
        return self.enabled


# 测试代码
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    print("=" * 60)
    print("系统通知管理器测试")
    print("=" * 60)
    
    # 创建通知管理器
    notifier = NotificationManager()
    
    if notifier.is_available():
        print("✓ 通知管理器初始化成功")
        
        # 测试基本通知
        print("\n测试1: 基本通知")
        notifier.notify("测试通知", "这是一条测试通知消息")
        
        import time
        time.sleep(2)
        
        # 测试姿态提醒
        print("\n测试2: 姿态提醒")
        notifier.notify_posture_alert('head_down')
        
        time.sleep(2)
        
        # 测试专注度提醒
        print("\n测试3: 专注度提醒")
        notifier.notify_focus_alert(45.5)
        
        time.sleep(2)
        
        # 测试会话完成通知
        print("\n测试4: 会话完成通知")
        notifier.notify_session_complete(3665, 75.8)
        
        time.sleep(2)
        
        # 测试成就通知
        print("\n测试5: 成就通知")
        notifier.notify_achievement("连续学习7天")
        
        print("\n✓ 所有测试完成")
        print("  请检查系统通知中心是否收到通知")
    else:
        print("✗ 通知管理器不可用")
        print("  请安装: pip install plyer")
    
    print("=" * 60)
