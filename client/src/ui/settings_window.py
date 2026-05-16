"""
设置窗口 - Week 6 Day 2
"""

from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QVBoxLayout, QHBoxLayout, QWidget,
    QLabel, QComboBox, QSlider, QPushButton, QCheckBox,
    QSpinBox, QLineEdit, QGroupBox, QFormLayout, QMessageBox,
    QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from typing import Optional, Dict


class SettingsWindow(QDialog):
    """系统设置窗口"""

    # 定义信号
    settings_changed = pyqtSignal(dict)  # 设置变更信号

    def __init__(self, user_info: dict, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        self.settings = {}  # 当前设置

        self._init_ui()
        self._load_settings()

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("系统设置")
        self.setMinimumSize(800, 600)

        # 主布局
        layout = QVBoxLayout()

        # 创建标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self._create_basic_tab(), "基本设置")
        self.tab_widget.addTab(self._create_detection_tab(), "检测设置")
        self.tab_widget.addTab(self._create_alert_tab(), "提醒设置")
        self.tab_widget.addTab(self._create_network_tab(), "网络设置")
        self.tab_widget.addTab(self._create_display_tab(), "显示设置")

        layout.addWidget(self.tab_widget)

        # 底部按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.save_btn = QPushButton("保存设置")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 14px;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.save_btn.clicked.connect(self._save_settings)
        button_layout.addWidget(self.save_btn)

        self.reset_btn = QPushButton("恢复默认")
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFA500;
                color: white;
                font-size: 14px;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #FF8C00;
            }
        """)
        self.reset_btn.clicked.connect(self._reset_settings)
        button_layout.addWidget(self.reset_btn)

        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #808080;
                color: white;
                font-size: 14px;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #696969;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    
    def _create_scrollable_tab(self, content_widget: QWidget) -> QWidget:
        """将内容包装为可滚动区域"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content_widget)
        return scroll

    def _create_basic_tab(self) -> QWidget:
        """创建基本设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 用户信息组
        user_group = QGroupBox("用户信息")
        user_layout = QFormLayout()
        user_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.username_label = QLabel(self.user_info.get('username', ''))
        user_layout.addRow("用户名:", self.username_label)

        self.email_label = QLabel(self.user_info.get('email', '未设置'))
        user_layout.addRow("邮箱:", self.email_label)

        user_group.setLayout(user_layout)
        layout.addWidget(user_group)

        # 密码修改组
        password_group = QGroupBox("密码修改")
        password_layout = QFormLayout()
        password_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.old_password_edit = QLineEdit()
        self.old_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.old_password_edit.setPlaceholderText("输入当前密码")
        password_layout.addRow("当前密码:", self.old_password_edit)

        self.new_password_edit = QLineEdit()
        self.new_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_edit.setPlaceholderText("输入新密码")
        password_layout.addRow("新密码:", self.new_password_edit)

        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_edit.setPlaceholderText("再次输入新密码")
        password_layout.addRow("确认密码:", self.confirm_password_edit)

        self.change_password_btn = QPushButton("修改密码")
        self.change_password_btn.clicked.connect(self._change_password)
        password_layout.addRow("", self.change_password_btn)

        password_group.setLayout(password_layout)
        layout.addWidget(password_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)
    
    def _create_detection_tab(self) -> QWidget:
        """创建检测设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 摄像头设置组
        camera_group = QGroupBox("摄像头设置")
        camera_layout = QFormLayout()
        camera_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.camera_combo = QComboBox()
        self.camera_combo.addItems(["摄像头 0", "摄像头 1", "摄像头 2"])
        camera_layout.addRow("摄像头选择:", self.camera_combo)

        test_camera_btn = QPushButton("测试摄像头")
        test_camera_btn.clicked.connect(self._test_camera)
        camera_layout.addRow("", test_camera_btn)

        camera_group.setLayout(camera_layout)
        layout.addWidget(camera_group)

        # 检测灵敏度组
        sensitivity_group = QGroupBox("检测灵敏度")
        sensitivity_layout = QVBoxLayout()

        # 总体灵敏度
        sens_layout = QHBoxLayout()
        sens_layout.addWidget(QLabel("检测灵敏度:"))
        self.sensitivity_slider = QSlider(Qt.Orientation.Horizontal)
        self.sensitivity_slider.setRange(0, 100)
        self.sensitivity_slider.setValue(50)
        self.sensitivity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.sensitivity_slider.setTickInterval(10)
        sens_layout.addWidget(self.sensitivity_slider)
        self.sensitivity_value_label = QLabel("50%")
        self.sensitivity_slider.valueChanged.connect(
            lambda v: self.sensitivity_value_label.setText(f"{v}%")
        )
        sens_layout.addWidget(self.sensitivity_value_label)
        sensitivity_layout.addLayout(sens_layout)

        # 专注度阈值
        focus_layout = QHBoxLayout()
        focus_layout.addWidget(QLabel("专注度阈值:"))
        self.focus_threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self.focus_threshold_slider.setRange(0, 100)
        self.focus_threshold_slider.setValue(70)
        self.focus_threshold_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.focus_threshold_slider.setTickInterval(10)
        focus_layout.addWidget(self.focus_threshold_slider)
        self.focus_threshold_value_label = QLabel("70%")
        self.focus_threshold_slider.valueChanged.connect(
            lambda v: self.focus_threshold_value_label.setText(f"{v}%")
        )
        focus_layout.addWidget(self.focus_threshold_value_label)
        sensitivity_layout.addLayout(focus_layout)

        sensitivity_group.setLayout(sensitivity_layout)
        layout.addWidget(sensitivity_group)

        # 异常事件阈值组
        event_group = QGroupBox("异常事件阈值")
        event_layout = QVBoxLayout()

        # 低头检测
        head_down_layout = QHBoxLayout()
        head_down_layout.addWidget(QLabel("低头检测:"))
        self.head_down_slider = QSlider(Qt.Orientation.Horizontal)
        self.head_down_slider.setRange(0, 100)
        self.head_down_slider.setValue(50)
        head_down_layout.addWidget(self.head_down_slider)
        self.head_down_value_label = QLabel("50%")
        self.head_down_slider.valueChanged.connect(
            lambda v: self.head_down_value_label.setText(f"{v}%")
        )
        head_down_layout.addWidget(self.head_down_value_label)
        event_layout.addLayout(head_down_layout)

        # 趴桌检测
        laying_layout = QHBoxLayout()
        laying_layout.addWidget(QLabel("趴桌检测:"))
        self.laying_slider = QSlider(Qt.Orientation.Horizontal)
        self.laying_slider.setRange(0, 100)
        self.laying_slider.setValue(50)
        laying_layout.addWidget(self.laying_slider)
        self.laying_value_label = QLabel("50%")
        self.laying_slider.valueChanged.connect(
            lambda v: self.laying_value_label.setText(f"{v}%")
        )
        laying_layout.addWidget(self.laying_value_label)
        event_layout.addLayout(laying_layout)

        # 东张西望检测
        looking_layout = QHBoxLayout()
        looking_layout.addWidget(QLabel("东张西望:"))
        self.looking_slider = QSlider(Qt.Orientation.Horizontal)
        self.looking_slider.setRange(0, 100)
        self.looking_slider.setValue(50)
        looking_layout.addWidget(self.looking_slider)
        self.looking_value_label = QLabel("50%")
        self.looking_slider.valueChanged.connect(
            lambda v: self.looking_value_label.setText(f"{v}%")
        )
        looking_layout.addWidget(self.looking_value_label)
        event_layout.addLayout(looking_layout)

        event_group.setLayout(event_layout)
        layout.addWidget(event_group)

        # 检测功能开关组
        feature_group = QGroupBox("检测功能")
        feature_layout = QVBoxLayout()

        self.posture_check = QCheckBox("启用姿态检测")
        self.posture_check.setChecked(True)
        feature_layout.addWidget(self.posture_check)

        self.focus_check = QCheckBox("启用专注度分析")
        self.focus_check.setChecked(True)
        feature_layout.addWidget(self.focus_check)

        # 物体检测设置（默认关闭）
        object_settings_layout = QVBoxLayout()
        self.object_check = QCheckBox("启用物体检测")
        self.object_check.setChecked(False)
        self.object_check.setToolTip("启用后将在学习时检测桌面物品（如手机、笔、尺子等）")
        self.object_check.stateChanged.connect(self._on_object_detection_toggled)
        object_settings_layout.addWidget(self.object_check)

        # YOLO模型设置
        yolo_layout = QHBoxLayout()
        yolo_layout.addWidget(QLabel("YOLO置信度:"))
        self.yolo_conf_slider = QSlider(Qt.Orientation.Horizontal)
        self.yolo_conf_slider.setRange(30, 90)
        self.yolo_conf_slider.setValue(50)
        self.yolo_conf_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        yolo_layout.addWidget(self.yolo_conf_slider)
        self.yolo_conf_label = QLabel("50%")
        self.yolo_conf_slider.valueChanged.connect(
            lambda v: self.yolo_conf_label.setText(f"{v}%")
        )
        yolo_layout.addWidget(self.yolo_conf_label)
        object_settings_layout.addLayout(yolo_layout)

        # 手机告警开关
        self.phone_alert_check = QCheckBox("检测到手机时告警")
        self.phone_alert_check.setChecked(True)
        self.phone_alert_check.setEnabled(False)
        object_settings_layout.addWidget(self.phone_alert_check)

        feature_layout.addLayout(object_settings_layout)

        feature_group.setLayout(feature_layout)
        layout.addWidget(feature_group)

        # 检测频率
        fps_group = QGroupBox("检测频率")
        fps_layout = QFormLayout()
        fps_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.fps_combo = QComboBox()
        self.fps_combo.addItems(["10 fps", "15 fps", "20 fps", "30 fps"])
        self.fps_combo.setCurrentText("15 fps")
        fps_layout.addRow("帧率:", self.fps_combo)

        fps_group.setLayout(fps_layout)
        layout.addWidget(fps_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    
    def _create_alert_tab(self) -> QWidget:
        """创建提醒设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 提醒方式组
        method_group = QGroupBox("提醒方式")
        method_layout = QVBoxLayout()

        self.popup_check = QCheckBox("弹窗提醒")
        self.popup_check.setChecked(True)
        method_layout.addWidget(self.popup_check)

        self.voice_check = QCheckBox("语音提醒（TTS）")
        self.voice_check.setChecked(True)
        method_layout.addWidget(self.voice_check)

        self.notification_check = QCheckBox("系统通知")
        self.notification_check.setChecked(True)
        method_layout.addWidget(self.notification_check)

        self.sound_check = QCheckBox("声音提醒")
        self.sound_check.setChecked(True)
        method_layout.addWidget(self.sound_check)

        method_group.setLayout(method_layout)
        layout.addWidget(method_group)

        # 音量设置组
        volume_group = QGroupBox("音量设置")
        volume_layout = QVBoxLayout()

        # TTS音量
        tts_volume_layout = QHBoxLayout()
        tts_volume_layout.addWidget(QLabel("语音音量:"))
        self.tts_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.tts_volume_slider.setRange(0, 100)
        self.tts_volume_slider.setValue(80)
        tts_volume_layout.addWidget(self.tts_volume_slider)
        self.tts_volume_label = QLabel("80%")
        self.tts_volume_slider.valueChanged.connect(
            lambda v: self.tts_volume_label.setText(f"{v}%")
        )
        tts_volume_layout.addWidget(self.tts_volume_label)
        volume_layout.addLayout(tts_volume_layout)

        # 声音音量
        sound_volume_layout = QHBoxLayout()
        sound_volume_layout.addWidget(QLabel("提示音量:"))
        self.sound_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.sound_volume_slider.setRange(0, 100)
        self.sound_volume_slider.setValue(50)
        sound_volume_layout.addWidget(self.sound_volume_slider)
        self.sound_volume_label = QLabel("50%")
        self.sound_volume_slider.valueChanged.connect(
            lambda v: self.sound_volume_label.setText(f"{v}%")
        )
        sound_volume_layout.addWidget(self.sound_volume_label)
        volume_layout.addLayout(sound_volume_layout)

        volume_group.setLayout(volume_layout)
        layout.addWidget(volume_group)

        # 提醒频率组
        frequency_group = QGroupBox("提醒频率")
        frequency_layout = QFormLayout()
        frequency_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.posture_interval_spin = QSpinBox()
        self.posture_interval_spin.setRange(60, 3600)  # 最小60秒
        self.posture_interval_spin.setValue(300)
        self.posture_interval_spin.setSuffix(" 秒")
        self.posture_interval_spin.setToolTip("姿态提醒间隔，最小60秒")
        frequency_layout.addRow("姿态提醒间隔:", self.posture_interval_spin)

        self.focus_interval_spin = QSpinBox()
        self.focus_interval_spin.setRange(60, 3600)  # 最小60秒
        self.focus_interval_spin.setValue(600)
        self.focus_interval_spin.setSuffix(" 秒")
        self.focus_interval_spin.setToolTip("专注度提醒间隔，最小60秒")
        frequency_layout.addRow("专注度提醒间隔:", self.focus_interval_spin)

        self.health_interval_spin = QSpinBox()
        self.health_interval_spin.setRange(300, 7200)  # 最小5分钟
        self.health_interval_spin.setValue(1800)
        self.health_interval_spin.setSuffix(" 秒")
        self.health_interval_spin.setToolTip("健康提醒间隔，最小300秒（5分钟）")
        frequency_layout.addRow("健康提醒间隔:", self.health_interval_spin)

        frequency_group.setLayout(frequency_layout)
        layout.addWidget(frequency_group)

        # 免打扰时段组
        quiet_group = QGroupBox("免打扰时段")
        quiet_layout = QVBoxLayout()

        self.quiet_enabled_check = QCheckBox("启用免打扰")
        self.quiet_enabled_check.setChecked(False)
        quiet_layout.addWidget(self.quiet_enabled_check)

        quiet_time_layout = QHBoxLayout()
        quiet_time_layout.addWidget(QLabel("时段:"))

        self.quiet_start_spin = QSpinBox()
        self.quiet_start_spin.setRange(0, 23)
        self.quiet_start_spin.setValue(22)
        self.quiet_start_spin.setSuffix(" 时")
        quiet_time_layout.addWidget(self.quiet_start_spin)

        quiet_time_layout.addWidget(QLabel("至"))

        self.quiet_end_spin = QSpinBox()
        self.quiet_end_spin.setRange(0, 23)
        self.quiet_end_spin.setValue(7)
        self.quiet_end_spin.setSuffix(" 时")
        quiet_time_layout.addWidget(self.quiet_end_spin)

        quiet_time_layout.addStretch()
        quiet_layout.addLayout(quiet_time_layout)

        quiet_group.setLayout(quiet_layout)
        layout.addWidget(quiet_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    def _create_network_tab(self) -> QWidget:
        """创建网络设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 服务器设置组
        server_group = QGroupBox("服务器设置")
        server_layout = QFormLayout()
        server_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.server_url_edit = QLineEdit()
        self.server_url_edit.setText("http://localhost:8000")
        self.server_url_edit.setPlaceholderText("输入服务器地址")
        server_layout.addRow("服务器地址:", self.server_url_edit)

        test_connection_btn = QPushButton("测试连接")
        test_connection_btn.clicked.connect(self._test_connection)
        server_layout.addRow("", test_connection_btn)

        server_group.setLayout(server_layout)
        layout.addWidget(server_group)

        # 连接设置组
        connection_group = QGroupBox("连接设置")
        connection_layout = QFormLayout()
        connection_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 60)
        self.timeout_spin.setValue(30)
        self.timeout_spin.setSuffix(" 秒")
        connection_layout.addRow("连接超时:", self.timeout_spin)

        self.auto_reconnect_check = QCheckBox("自动重连")
        self.auto_reconnect_check.setChecked(True)
        connection_layout.addRow("", self.auto_reconnect_check)

        connection_group.setLayout(connection_layout)
        layout.addWidget(connection_group)

        # 数据同步组
        sync_group = QGroupBox("数据同步")
        sync_layout = QVBoxLayout()

        self.offline_mode_check = QCheckBox("离线模式（不连接服务器）")
        self.offline_mode_check.setChecked(False)
        sync_layout.addWidget(self.offline_mode_check)

        self.auto_sync_check = QCheckBox("自动同步数据")
        self.auto_sync_check.setChecked(True)
        sync_layout.addWidget(self.auto_sync_check)

        sync_interval_layout = QHBoxLayout()
        sync_interval_layout.addWidget(QLabel("同步间隔:"))
        self.sync_interval_spin = QSpinBox()
        self.sync_interval_spin.setRange(1, 60)
        self.sync_interval_spin.setValue(5)
        self.sync_interval_spin.setSuffix(" 分钟")
        sync_interval_layout.addWidget(self.sync_interval_spin)
        sync_interval_layout.addStretch()
        sync_layout.addLayout(sync_interval_layout)

        sync_group.setLayout(sync_layout)
        layout.addWidget(sync_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    def _create_display_tab(self) -> QWidget:
        """创建显示设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 主题设置组
        theme_group = QGroupBox("主题设置")
        theme_layout = QFormLayout()
        theme_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["浅色主题", "深色主题"])
        self.theme_combo.setCurrentText("浅色主题")
        theme_layout.addRow("主题:", self.theme_combo)

        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)

        # 字体设置组
        font_group = QGroupBox("字体设置")
        font_layout = QFormLayout()
        font_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 20)
        self.font_size_spin.setValue(12)
        self.font_size_spin.setSuffix(" pt")
        font_layout.addRow("字体大小:", self.font_size_spin)

        font_group.setLayout(font_layout)
        layout.addWidget(font_group)

        # 窗口设置组
        window_group = QGroupBox("窗口设置")
        window_layout = QVBoxLayout()

        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("窗口透明度:"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(50, 100)
        self.opacity_slider.setValue(100)
        opacity_layout.addWidget(self.opacity_slider)
        self.opacity_label = QLabel("100%")
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"{v}%")
        )
        opacity_layout.addWidget(self.opacity_label)
        window_layout.addLayout(opacity_layout)

        self.always_on_top_check = QCheckBox("窗口置顶")
        self.always_on_top_check.setChecked(False)
        window_layout.addWidget(self.always_on_top_check)

        window_group.setLayout(window_layout)
        layout.addWidget(window_group)

        # 语言设置组
        language_group = QGroupBox("语言设置")
        language_layout = QFormLayout()
        language_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.language_combo = QComboBox()
        self.language_combo.addItems(["简体中文", "English"])
        self.language_combo.setCurrentText("简体中文")
        self.language_combo.setEnabled(False)  # 暂未实现多语言
        language_layout.addRow("界面语言:", self.language_combo)

        language_group.setLayout(language_layout)
        layout.addWidget(language_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    
    def _load_settings(self):
        """从数据库加载设置"""
        try:
            from data.local_db import LocalDatabase
            db = LocalDatabase()
            
            # 获取用户设置
            user_id = self.user_info.get('id')
            settings = db.get_user_settings(user_id)
            
            if settings:
                self.settings = settings
                self._apply_settings_to_ui()
            else:
                # 使用默认设置
                self.settings = self._get_default_settings()
            
            db.close()
            
        except Exception as e:
            print(f"加载设置失败: {e}")
            self.settings = self._get_default_settings()
    
    def _get_default_settings(self) -> dict:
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
            'yolo_confidence': 50,
            'phone_alert_enabled': True,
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
    
    def _apply_settings_to_ui(self):
        """将设置应用到UI控件"""
        # 检测设置
        self.camera_combo.setCurrentIndex(self.settings.get('camera_index', 0))
        self.sensitivity_slider.setValue(self.settings.get('detection_sensitivity', 50))
        self.focus_threshold_slider.setValue(self.settings.get('focus_threshold', 70))
        self.head_down_slider.setValue(self.settings.get('head_down_threshold', 50))
        self.laying_slider.setValue(self.settings.get('laying_threshold', 50))
        self.looking_slider.setValue(self.settings.get('looking_threshold', 50))
        self.posture_check.setChecked(self.settings.get('posture_enabled', True))
        self.focus_check.setChecked(self.settings.get('focus_enabled', True))
        self.object_check.setChecked(self.settings.get('object_enabled', False))
        self.yolo_conf_slider.setValue(self.settings.get('yolo_confidence', 50))
        self.phone_alert_check.setChecked(self.settings.get('phone_alert_enabled', True))
        self._on_object_detection_toggled(
            Qt.CheckState.Checked.value if self.settings.get('object_enabled', False) else Qt.CheckState.Unchecked.value
        )
        
        fps = self.settings.get('detection_fps', 15)
        self.fps_combo.setCurrentText(f"{fps} fps")
        
        # 提醒设置
        self.popup_check.setChecked(self.settings.get('popup_enabled', True))
        self.voice_check.setChecked(self.settings.get('voice_enabled', True))
        self.notification_check.setChecked(self.settings.get('notification_enabled', True))
        self.sound_check.setChecked(self.settings.get('sound_enabled', True))
        self.tts_volume_slider.setValue(self.settings.get('tts_volume', 80))
        self.sound_volume_slider.setValue(self.settings.get('sound_volume', 50))
        self.posture_interval_spin.setValue(self.settings.get('posture_interval', 300))
        self.focus_interval_spin.setValue(self.settings.get('focus_interval', 600))
        self.health_interval_spin.setValue(self.settings.get('health_interval', 1800))
        self.quiet_enabled_check.setChecked(self.settings.get('quiet_enabled', False))
        self.quiet_start_spin.setValue(self.settings.get('quiet_start', 22))
        self.quiet_end_spin.setValue(self.settings.get('quiet_end', 7))
        
        # 网络设置
        self.server_url_edit.setText(self.settings.get('server_url', 'http://localhost:8000'))
        self.timeout_spin.setValue(self.settings.get('timeout', 30))
        self.auto_reconnect_check.setChecked(self.settings.get('auto_reconnect', True))
        self.offline_mode_check.setChecked(self.settings.get('offline_mode', False))
        self.auto_sync_check.setChecked(self.settings.get('auto_sync', True))
        self.sync_interval_spin.setValue(self.settings.get('sync_interval', 5))
        
        # 显示设置
        theme = self.settings.get('theme', 'light')
        self.theme_combo.setCurrentText("浅色主题" if theme == 'light' else "深色主题")
        self.font_size_spin.setValue(self.settings.get('font_size', 12))
        self.opacity_slider.setValue(self.settings.get('opacity', 100))
        self.always_on_top_check.setChecked(self.settings.get('always_on_top', False))
    
    def _collect_settings_from_ui(self) -> dict:
        """从UI控件收集设置"""
        return {
            # 检测设置
            'camera_index': self.camera_combo.currentIndex(),
            'detection_sensitivity': self.sensitivity_slider.value(),
            'focus_threshold': self.focus_threshold_slider.value(),
            'head_down_threshold': self.head_down_slider.value(),
            'laying_threshold': self.laying_slider.value(),
            'looking_threshold': self.looking_slider.value(),
            'posture_enabled': self.posture_check.isChecked(),
            'focus_enabled': self.focus_check.isChecked(),
            'object_enabled': self.object_check.isChecked(),
            'yolo_confidence': self.yolo_conf_slider.value(),
            'phone_alert_enabled': self.phone_alert_check.isChecked(),
            'detection_fps': int(self.fps_combo.currentText().split()[0]),
            
            # 提醒设置
            'popup_enabled': self.popup_check.isChecked(),
            'voice_enabled': self.voice_check.isChecked(),
            'notification_enabled': self.notification_check.isChecked(),
            'sound_enabled': self.sound_check.isChecked(),
            'tts_volume': self.tts_volume_slider.value(),
            'sound_volume': self.sound_volume_slider.value(),
            'posture_interval': self.posture_interval_spin.value(),
            'focus_interval': self.focus_interval_spin.value(),
            'health_interval': self.health_interval_spin.value(),
            'quiet_enabled': self.quiet_enabled_check.isChecked(),
            'quiet_start': self.quiet_start_spin.value(),
            'quiet_end': self.quiet_end_spin.value(),
            
            # 网络设置
            'server_url': self.server_url_edit.text().strip(),
            'timeout': self.timeout_spin.value(),
            'auto_reconnect': self.auto_reconnect_check.isChecked(),
            'offline_mode': self.offline_mode_check.isChecked(),
            'auto_sync': self.auto_sync_check.isChecked(),
            'sync_interval': self.sync_interval_spin.value(),
            
            # 显示设置
            'theme': 'light' if self.theme_combo.currentText() == "浅色主题" else 'dark',
            'font_size': self.font_size_spin.value(),
            'opacity': self.opacity_slider.value(),
            'always_on_top': self.always_on_top_check.isChecked(),
            'language': 'zh_CN'
        }
    
    def _save_settings(self):
        """保存设置"""
        try:
            # 收集设置
            new_settings = self._collect_settings_from_ui()
            
            # 验证设置
            if not self._validate_settings(new_settings):
                return
            
            # 保存到数据库
            from data.local_db import LocalDatabase
            db = LocalDatabase()
            
            user_id = self.user_info.get('id')
            success = db.save_user_settings(user_id, new_settings)
            
            db.close()
            
            if success:
                self.settings = new_settings
                
                # 发送设置变更信号
                self.settings_changed.emit(new_settings)
                
                QMessageBox.information(self, "成功", "设置已保存")
                self.accept()
            else:
                QMessageBox.warning(self, "失败", "保存设置失败")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存设置时发生错误：\n{str(e)}")
    
    def _validate_settings(self, settings: dict) -> bool:
        """验证设置"""
        # 验证服务器地址
        server_url = settings.get('server_url', '')
        if not server_url:
            QMessageBox.warning(self, "验证失败", "服务器地址不能为空")
            self.tab_widget.setCurrentIndex(3)  # 切换到网络设置
            return False
        
        if not (server_url.startswith('http://') or server_url.startswith('https://')):
            QMessageBox.warning(self, "验证失败", "服务器地址格式不正确")
            self.tab_widget.setCurrentIndex(3)
            return False
        
        return True
    
    def _reset_settings(self):
        """恢复默认设置"""
        reply = QMessageBox.question(
            self, "确认",
            "确定要恢复默认设置吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.settings = self._get_default_settings()
            self._apply_settings_to_ui()
            QMessageBox.information(self, "完成", "已恢复默认设置")
    
    def _change_password(self):
        """修改密码"""
        old_password = self.old_password_edit.text().strip()
        new_password = self.new_password_edit.text().strip()
        confirm_password = self.confirm_password_edit.text().strip()
        
        # 验证输入
        if not old_password or not new_password or not confirm_password:
            QMessageBox.warning(self, "提示", "请填写所有密码字段")
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, "提示", "两次输入的新密码不一致")
            return
        
        if len(new_password) < 6:
            QMessageBox.warning(self, "提示", "新密码长度至少为6个字符")
            return
        
        # TODO: 调用API修改密码
        QMessageBox.information(self, "提示", "密码修改功能正在开发中...")
        
        # 清空密码字段
        self.old_password_edit.clear()
        self.new_password_edit.clear()
        self.confirm_password_edit.clear()
    
    def _test_camera(self):
        """测试摄像头"""
        camera_index = self.camera_combo.currentIndex()
        
        try:
            import cv2
            cap = cv2.VideoCapture(camera_index)
            
            if cap.isOpened():
                ret, frame = cap.read()
                cap.release()
                
                if ret:
                    QMessageBox.information(self, "成功", f"摄像头 {camera_index} 工作正常")
                else:
                    QMessageBox.warning(self, "失败", f"摄像头 {camera_index} 无法读取画面")
            else:
                QMessageBox.warning(self, "失败", f"无法打开摄像头 {camera_index}")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"测试摄像头时发生错误：\n{str(e)}")
    
    def _on_object_detection_toggled(self, state):
        """物体检测开关切换"""
        enabled = state == Qt.CheckState.Checked.value
        self.phone_alert_check.setEnabled(enabled)
        self.yolo_conf_slider.setEnabled(enabled)

    def _test_connection(self):
        """测试服务器连接"""
        server_url = self.server_url_edit.text().strip()
        
        if not server_url:
            QMessageBox.warning(self, "提示", "请输入服务器地址")
            return
        
        try:
            import requests
            response = requests.get(f"{server_url}/api/v1/health", timeout=5)
            
            if response.status_code == 200:
                QMessageBox.information(self, "成功", "服务器连接正常")
            else:
                QMessageBox.warning(self, "失败", f"服务器返回错误：{response.status_code}")
                
        except requests.exceptions.Timeout:
            QMessageBox.warning(self, "失败", "连接超时")
        except requests.exceptions.ConnectionError:
            QMessageBox.warning(self, "失败", "无法连接到服务器")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"测试连接时发生错误：\n{str(e)}")
    
    def get_settings(self) -> dict:
        """获取当前设置"""
        return self.settings.copy()


# 测试代码
if __name__ == '__main__':
    import sys
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    # 测试用户信息
    test_user = {
        'id': 1,
        'username': '测试用户',
        'email': 'test@example.com'
    }
    
    window = SettingsWindow(test_user)
    window.show()
    
    sys.exit(app.exec())
