"""
状态显示组件
"""

from datetime import datetime, timedelta
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGroupBox
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QFont


class StatusWidget(QWidget):
    """状态显示组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 状态数据
        self.focus_score = 0.0
        self.study_duration = 0  # 秒
        self.start_time = None
        self.connection_status = "未连接"
        self.posture_status = "未检测"
        
        # 今日统计
        self.today_study_time = 0
        self.today_focus_avg = 0.0
        self.today_alert_count = 0
        
        # 初始化UI
        self._init_ui()
        
        # 定时器更新学习时长
        self.duration_timer = QTimer()
        self.duration_timer.timeout.connect(self._update_duration)
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        
        # 专注度仪表盘
        self.focus_meter = FocusMeter()
        focus_group = QGroupBox("专注度")
        focus_layout = QVBoxLayout()
        focus_layout.addWidget(self.focus_meter)
        focus_group.setLayout(focus_layout)
        layout.addWidget(focus_group)
        
        # 学习时长
        self.duration_label = QLabel("学习时长: 00:00:00")
        self.duration_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.duration_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        duration_group = QGroupBox("当前会话")
        duration_layout = QVBoxLayout()
        duration_layout.addWidget(self.duration_label)
        duration_group.setLayout(duration_layout)
        layout.addWidget(duration_group)
        
        # 今日统计
        stats_group = QGroupBox("今日统计")
        stats_layout = QVBoxLayout()
        
        self.today_time_label = QLabel("学习时长: 0h 0m")
        self.today_focus_label = QLabel("平均专注度: 0%")
        self.today_alerts_label = QLabel("异常次数: 0次")
        
        stats_layout.addWidget(self.today_time_label)
        stats_layout.addWidget(self.today_focus_label)
        stats_layout.addWidget(self.today_alerts_label)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # 系统状态（连接状态已移除，改用轮询方案）
        status_group = QGroupBox("系统状态")
        status_layout = QVBoxLayout()
        
        # 连接状态已移除（改用轮询方案，不需要显示连接状态）
        # self.connection_label = QLabel("连接: 未连接")
        self.posture_label = QLabel("姿态: 未检测")
        
        # status_layout.addWidget(self.connection_label)
        status_layout.addWidget(self.posture_label)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def update_focus_score(self, score: float):
        """更新专注度得分"""
        self.focus_score = score
        self.focus_meter.set_value(score)
    
    def update_posture_status(self, status: str):
        """更新姿态状态"""
        self.posture_status = status
        self.posture_label.setText(f"姿态: {status}")
    
    # 连接状态更新方法已移除（改用轮询方案，不需要连接状态）
    # def update_connection_status(self, connected: bool):
    #     """更新连接状态"""
    #     self.connection_status = "已连接" if connected else "未连接"
    #     color = "green" if connected else "red"
    #     self.connection_label.setText(f"连接: {self.connection_status}")
    #     self.connection_label.setStyleSheet(f"color: {color}; font-weight: bold;")
    #     self.connection_label.setText(f"连接: {self.connection_status}")
    #     self.connection_label.setStyleSheet(f"color: {color};")
    
    def start_session(self):
        """开始学习会话"""
        self.start_time = datetime.now()
        self.study_duration = 0
        self.duration_timer.start(1000)  # 每秒更新
    
    def stop_session(self):
        """停止学习会话"""
        self.duration_timer.stop()
        self.start_time = None
    
    def pause_session(self):
        """暂停学习会话"""
        self.duration_timer.stop()
    
    def resume_session(self):
        """恢复学习会话"""
        if self.start_time:
            # 调整开始时间，补偿暂停的时间
            paused_duration = self.study_duration
            self.start_time = datetime.now() - timedelta(seconds=paused_duration)
            self.duration_timer.start(1000)
    
    def _update_duration(self):
        """更新学习时长"""
        if self.start_time:
            self.study_duration = int((datetime.now() - self.start_time).total_seconds())
            hours = self.study_duration // 3600
            minutes = (self.study_duration % 3600) // 60
            seconds = self.study_duration % 60
            self.duration_label.setText(f"学习时长: {hours:02d}:{minutes:02d}:{seconds:02d}")
    
    def update_today_stats(self, study_time: int, focus_avg: float, alert_count: int):
        """
        更新今日统计
        
        Args:
            study_time: 学习时长（秒）
            focus_avg: 平均专注度
            alert_count: 异常次数
        """
        self.today_study_time = study_time
        self.today_focus_avg = focus_avg
        self.today_alert_count = alert_count
        
        hours = study_time // 3600
        minutes = (study_time % 3600) // 60
        
        self.today_time_label.setText(f"学习时长: {hours}h {minutes}m")
        self.today_focus_label.setText(f"平均专注度: {focus_avg:.0f}%")
        self.today_alerts_label.setText(f"异常次数: {alert_count}次")


class FocusMeter(QWidget):
    """专注度仪表盘组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.value = 0.0
        self.setMinimumSize(200, 200)
    
    def set_value(self, value: float):
        """设置专注度值"""
        self.value = max(0.0, min(100.0, value))
        self.update()
    
    def paintEvent(self, event):
        """绘制仪表盘"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 计算中心和半径
        width = self.width()
        height = self.height()
        size = min(width, height)
        center_x = width // 2
        center_y = height // 2
        radius = size // 2 - 20
        
        # 绘制背景圆
        painter.setPen(QPen(QColor(200, 200, 200), 10))
        painter.drawArc(center_x - radius, center_y - radius, 
                       radius * 2, radius * 2, 0, 360 * 16)
        
        # 根据分数选择颜色
        if self.value >= 80:
            color = QColor(0, 200, 0)  # 绿色
        elif self.value >= 60:
            color = QColor(255, 215, 0)  # 黄色
        else:
            color = QColor(255, 0, 0)  # 红色
        
        # 绘制进度弧
        painter.setPen(QPen(color, 10))
        span_angle = int(360 * 16 * (self.value / 100))
        painter.drawArc(center_x - radius, center_y - radius,
                       radius * 2, radius * 2, 90 * 16, -span_angle)
        
        # 绘制文字
        painter.setPen(QColor(0, 0, 0))
        font = QFont()
        font.setPointSize(24)
        font.setBold(True)
        painter.setFont(font)
        text = f"{self.value:.0f}%"
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, text)
