"""
主监控窗口
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QMessageBox, QSplitter
)
from PyQt6.QtCore import Qt, QTimer, pyqtSlot, pyqtSignal
from PyQt6.QtGui import QAction

from ui.components.camera_widget import CameraWidget
from ui.components.status_widget import StatusWidget
from ui.components.message_panel import MessagePanel
from data.session_manager import SessionManager
from api.websocket_client import WebSocketClient, ConnectionState
from core.status_aggregator import StatusAggregator
from api.data_sync import DataSyncManager
from data.local_db import LocalDatabase
from utils.settings_manager import SettingsManager
from utils.settings_applier import SettingsApplier
from alerts.alert_manager import AlertManager
from ui.data_management_dialog import DataManagementDialog
from ui.animations.animation_manager import AnimationManager, AnimationType
from ui.utils.responsive_layout import ResponsiveLayoutManager
from ui.utils.theme_manager import ThemeManager
from ui.utils.accessibility import get_accessibility_manager
from utils.performance_monitor import get_performance_monitor


class MainWindow(QMainWindow):
    """主监控窗口"""
    
    # 定义信号
    sync_result_signal = pyqtSignal(dict)
    sync_error_signal = pyqtSignal(str)
    sync_button_enable_signal = pyqtSignal()  # 用于恢复同步按钮
    new_messages_signal = pyqtSignal(list)  # 新消息信号（用于轮询兜底）
    
    def __init__(self, user_info: dict, api_client=None, pre_initialized: dict = None):
        super().__init__()

        self.user_info = user_info
        self.is_studying = False
        self.is_paused = False

        # 保存API客户端引用
        self.api_client = api_client

        # 使用预初始化的组件（如果有）
        if pre_initialized:
            self.session_manager = pre_initialized.get('session_manager')
            self.settings_manager = pre_initialized.get('settings_manager')
            self.alert_manager = pre_initialized.get('alert_manager')
        else:
            # 原来的初始化逻辑（保持向后兼容）
            self.session_manager = SessionManager(
                user_id=user_info.get('id'),
                api_client=api_client
            )
            self.settings_manager = SettingsManager()
            self.settings_manager.initialize(user_info.get('id'))
            self.alert_manager = AlertManager(user_id=user_info.get('id'))

        # 初始化WebSocket客户端
        self.ws_client = WebSocketClient(base_url="ws://localhost:8000")
        self.ws_client.state_changed.connect(self._on_ws_state_changed)
        self.ws_client.message_received.connect(self._on_ws_message_received)
        self.ws_client.error_occurred.connect(self._on_ws_error)
        self.ws_connected = False

        # 初始化状态聚合器
        self.status_aggregator = StatusAggregator(window_size=5)
        
        # 初始化数据同步管理器
        # 注意：不在这里创建LocalDatabase，因为会有线程安全问题
        # 在同步线程中创建独立的数据库连接
        if api_client:
            self.data_sync_manager = DataSyncManager(api_client, None)
        else:
            self.data_sync_manager = None

        # 如果没有预初始化组件，则初始化设置管理器
        if pre_initialized:
            # 使用预初始化的组件
            self.settings_applier = SettingsApplier()
            self.settings_applier.set_alert_manager(self.alert_manager)
        else:
            # 原来的初始化逻辑（保持向后兼容）
            self.settings_manager = SettingsManager()
            self.settings_manager.initialize(user_info.get('id'))
            self.alert_manager = AlertManager(user_id=user_info.get('id'))
            self.settings_applier = SettingsApplier()
            self.settings_applier.set_alert_manager(self.alert_manager)
        
        # 初始化动画管理器
        self.animation_manager = AnimationManager()
        
        # 初始化响应式布局管理器
        self.responsive_layout_manager = ResponsiveLayoutManager()
        
        # 初始化主题管理器
        self.theme_manager = ThemeManager()
        
        # 初始化可访问性管理器
        self.accessibility_manager = get_accessibility_manager()
        
        # 初始化性能监控器
        self.performance_monitor = get_performance_monitor()
        self.performance_monitor.start_monitoring(interval_ms=5000)  # 每5秒检查一次

        # 初始化物体检测状态
        self._phone_detection_start_time = None  # 手机检测开始时间
        self._phone_total_duration = 0  # 手机累计使用时长（秒）
        self._last_detection_upload_time = None  # 上次检测上传时间
        self._detection_upload_interval = 10  # 检测上传间隔（秒）

        # 初始化UI
        self._init_ui()
        
        # 连接信号
        self._connect_signals()

        # 加载今日统计
        self._load_today_stats()

        # 加载物体检测设置（延迟加载，确保摄像头组件已初始化）
        QTimer.singleShot(500, self._load_object_detection_settings)

        # 创建定时器用于状态上报
        self.report_timer = QTimer()
        self.report_timer.timeout.connect(self._on_report_timer)
        self.report_timer.setInterval(5000)  # 5秒
        self._stats_refresh_counter = 0  # 统计刷新计数器
        
        # 创建自动同步定时器（每2分钟，加快异常次数同步）
        self.sync_timer = QTimer()
        self.sync_timer.timeout.connect(self._auto_sync_data)
        self.sync_timer.setInterval(120000)  # 2分钟 = 120000毫秒（从5分钟改为2分钟）
        
        # 创建同步状态更新定时器（每10秒）
        self.sync_status_timer = QTimer()
        self.sync_status_timer.timeout.connect(self._update_sync_status)
        self.sync_status_timer.setInterval(10000)  # 10秒
        
        # 创建消息轮询定时器（60秒兜底，WebSocket 为主通道）
        self.message_poll_timer = QTimer()
        self.message_poll_timer.timeout.connect(self._poll_messages)
        self.message_poll_timer.setInterval(60000)  # 60秒（WS推送为主，轮询仅兜底）
        
        # 启动同步状态定时器
        if self.data_sync_manager:
            self.sync_status_timer.start()
            
            # 连接同步信号
            self.sync_result_signal.connect(self._show_sync_result)
            self.sync_error_signal.connect(self._show_sync_error)
            self.sync_button_enable_signal.connect(self._enable_sync_button)
        
        # 连接新消息信号
        self.new_messages_signal.connect(self._handle_new_messages)
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("作业陪伴系统 - 学习监控")
        self.setGeometry(100, 100, 1400, 800)  # 增加窗口宽度以容纳消息面板
        
        # 创建菜单栏
        self._create_menu_bar()
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout()
        
        # 创建主分割器（三列布局）
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：摄像头显示
        self.camera_widget = CameraWidget()
        main_splitter.addWidget(self.camera_widget)
        
        # 将摄像头组件设置到设置应用器
        self.settings_applier.set_camera_widget(self.camera_widget)
        
        # 应用初始设置
        self.settings_applier.apply_all_settings()
        
        # 中间：状态面板
        middle_panel = QWidget()
        middle_layout = QVBoxLayout()
        
        # 用户信息
        user_label = QLabel(f"欢迎，{self.user_info.get('username', '用户')}！")
        user_label.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px;")
        middle_layout.addWidget(user_label)
        
        # 状态组件
        self.status_widget = StatusWidget()
        middle_layout.addWidget(self.status_widget)
        
        # 控制按钮
        control_layout = self._create_control_buttons()
        middle_layout.addLayout(control_layout)
        
        middle_panel.setLayout(middle_layout)
        main_splitter.addWidget(middle_panel)
        
        # 右侧：消息面板
        self.message_panel = MessagePanel(self.session_manager.db, self.api_client, self)
        main_splitter.addWidget(self.message_panel)
        
        # 设置分割器比例 (摄像头:状态:消息 = 3:2:2)
        main_splitter.setStretchFactor(0, 3)
        main_splitter.setStretchFactor(1, 2)
        main_splitter.setStretchFactor(2, 2)
        
        main_layout.addWidget(main_splitter)
        central_widget.setLayout(main_layout)
        
        # 状态栏
        self.statusBar().showMessage("就绪")

        # 添加心跳状态指示器到状态栏
        self.heartbeat_indicator = QLabel("⚫ WS: 未连接")
        self.heartbeat_indicator.setStyleSheet("padding: 0 10px; color: gray;")
        self.statusBar().addPermanentWidget(self.heartbeat_indicator)

        # 添加同步状态标签到状态栏
        if self.data_sync_manager:
            self.sync_status_label = QLabel("同步状态: 检查中...")
            self.sync_status_label.setStyleSheet("padding: 0 10px;")
            self.statusBar().addPermanentWidget(self.sync_status_label)
        
        # 应用可访问性设置
        self._apply_accessibility_features()
    
    def _create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        # 添加手动同步菜单项
        if self.data_sync_manager:
            sync_action = QAction("同步数据", self)
            sync_action.triggered.connect(self._manual_sync)
            file_menu.addAction(sync_action)
            file_menu.addSeparator()
        
        # 移除"查看消息"菜单项（现在有专门的消息面板）
        # messages_action = QAction("查看消息", self)
        # messages_action.triggered.connect(self._show_messages)
        # file_menu.addAction(messages_action)
        # file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 数据菜单
        data_menu = menubar.addMenu("数据")
        
        statistics_action = QAction("统计分析", self)
        statistics_action.triggered.connect(self._show_statistics)
        data_menu.addAction(statistics_action)
        
        # 注释掉高级功能（用户不需要）
        # behavior_analysis_action = QAction("异常行为分析", self)
        # behavior_analysis_action.triggered.connect(self._show_behavior_analysis)
        # data_menu.addAction(behavior_analysis_action)
        
        # achievement_action = QAction("学习成就", self)
        # achievement_action.triggered.connect(self._show_achievements)
        # data_menu.addAction(achievement_action)
        
        # ai_advisor_action = QAction("AI智能建议", self)
        # ai_advisor_action.triggered.connect(self._show_ai_advisor)
        # data_menu.addAction(ai_advisor_action)
        
        data_menu.addSeparator()
        
        data_management_action = QAction("数据管理", self)
        data_management_action.triggered.connect(self._show_data_management)
        data_menu.addAction(data_management_action)
        
        # 设置菜单
        settings_menu = menubar.addMenu("设置")
        
        system_settings_action = QAction("系统设置", self)
        system_settings_action.setShortcut("Ctrl+,")
        system_settings_action.setToolTip("打开系统设置 (Ctrl+,)")
        system_settings_action.triggered.connect(self._show_system_settings)
        settings_menu.addAction(system_settings_action)
        
        settings_menu.addSeparator()
        
        camera_action = QAction("摄像头设置", self)
        camera_action.triggered.connect(self._show_camera_settings)
        settings_menu.addAction(camera_action)
        
        # 视图菜单
        view_menu = menubar.addMenu("视图")
        
        theme_toggle_action = QAction("切换主题", self)
        theme_toggle_action.setShortcut("Ctrl+T")
        theme_toggle_action.setToolTip("切换浅色/深色主题 (Ctrl+T)")
        theme_toggle_action.triggered.connect(self._toggle_theme)
        view_menu.addAction(theme_toggle_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _create_control_buttons(self) -> QVBoxLayout:
        """创建控制按钮"""
        layout = QVBoxLayout()
        
        # 开始学习按钮
        self.start_button = QPushButton("开始学习")
        self.start_button.setShortcut("Ctrl+S")
        self.start_button.setToolTip("开始学习会话 (Ctrl+S)")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.start_button.clicked.connect(self._on_start_study)
        layout.addWidget(self.start_button)
        
        # 暂停按钮
        self.pause_button = QPushButton("暂停")
        self.pause_button.setShortcut("Ctrl+P")
        self.pause_button.setToolTip("暂停/继续学习 (Ctrl+P)")
        self.pause_button.setStyleSheet("""
            QPushButton {
                background-color: #FFA500;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #FF8C00;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.pause_button.clicked.connect(self._on_pause_study)
        self.pause_button.setEnabled(False)
        layout.addWidget(self.pause_button)
        
        # 结束学习按钮
        self.stop_button = QPushButton("结束学习")
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.stop_button.clicked.connect(self._on_stop_study)
        self.stop_button.setEnabled(False)
        layout.addWidget(self.stop_button)
        
        # 查看统计按钮
        self.stats_button = QPushButton("查看统计")
        self.stats_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        self.stats_button.clicked.connect(self._on_view_stats)
        layout.addWidget(self.stats_button)

        # 物体检测主按钮
        self.object_detection_button = QPushButton("启动物体检测")
        self.object_detection_button.setStyleSheet("""
            QPushButton {
                background-color: #008080;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #006666;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.object_detection_button.clicked.connect(self._toggle_object_detection)
        layout.addWidget(self.object_detection_button)

        # 手动同步按钮
        if self.data_sync_manager:
            self.sync_button = QPushButton("同步数据")
            self.sync_button.setStyleSheet("""
                QPushButton {
                    background-color: #9C27B0;
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    padding: 10px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #7B1FA2;
                }
            """)
            self.sync_button.clicked.connect(self._manual_sync)
            layout.addWidget(self.sync_button)
        
        return layout
    
    def _connect_signals(self):
        """连接信号"""
        self.camera_widget.detection_updated.connect(self._on_detection_updated)
    
    def _on_start_study(self):
        """开始学习"""
        # 显示加载提示
        self.statusBar().showMessage("正在准备启动...")
        self.start_button.setEnabled(False)
        self.start_button.setText("初始化中...")
        
        # 使用QTimer延迟执行，避免阻塞UI
        # 增加延迟到300ms以确保Qt窗口完全稳定
        QTimer.singleShot(300, self._start_study_delayed)
    
    def _start_study_delayed(self):
        """延迟执行的开始学习逻辑"""
        try:
            # 1. 检查摄像头（先检查硬件）
            # 添加细粒度的进度反馈
            self.statusBar().showMessage("正在打开摄像头...")
            if not self.camera_widget.start():
                # 区分摄像头硬件错误
                QMessageBox.critical(
                    self, "摄像头错误",
                    "无法打开摄像头硬件。\n\n"
                    "请检查：\n"
                    "1. 摄像头是否正确连接\n"
                    "2. 摄像头是否被其他程序占用\n"
                    "3. 摄像头驱动是否正常"
                )
                self.start_button.setEnabled(True)
                self.start_button.setText("开始学习")
                self.statusBar().showMessage("就绪")
                return
            
            # 摄像头打开成功，显示检测器初始化状态
            self.statusBar().showMessage("正在初始化检测器...")
            
            # Animate camera widget fade-in
            self.animation_manager.fade_in(self.camera_widget, duration=300)
            
            # 2. WebSocket已移除，改用轮询方案
            # 不再需要建立WebSocket连接
            
            # 3. 创建本地学习会话
            self.statusBar().showMessage("正在创建学习会话...")
            try:
                local_session_id = self.session_manager.start_session()
                print(f"✓ 本地学习会话已创建: {local_session_id}")
            except Exception as e:
                # 区分会话创建错误
                QMessageBox.critical(
                    self, "会话创建错误",
                    f"无法创建学习会话。\n\n"
                    f"错误详情: {str(e)}\n\n"
                    f"请尝试重新启动应用程序。"
                )
                self.camera_widget.stop()
                self.start_button.setEnabled(True)
                self.start_button.setText("开始学习")
                self.statusBar().showMessage("就绪")
                return

            # 4. 更新状态
            self.is_studying = True
            self.is_paused = False
            
            # 6. 更新按钮状态
            self.start_button.setText("开始学习")
            self.pause_button.setEnabled(True)
            self.stop_button.setEnabled(True)
            
            # 7. 启动状态组件
            self.status_widget.start_session()
            
            # 8. 启动定时上报
            self.report_timer.start()
            
            # 9. 启动自动同步定时器
            if self.data_sync_manager:
                self.sync_timer.start()
            
            # 10. 启动消息轮询定时器（60秒兜底，WS推送为主）
            if self.api_client:
                self.message_poll_timer.start()
                # 立即轮询一次，获取离线期间的消息
                self._poll_messages()
                print("✓ 消息兜底轮询已启动（每60秒）")

            # 11. 启动WebSocket连接（主通道，替代HTTP心跳）
            if self.api_client:
                self._connect_websocket()

            # 13. 更新状态栏
            self.statusBar().showMessage("学习中...")
            
        except Exception as e:
            # 区分不同类型的启动错误
            error_type = type(e).__name__
            QMessageBox.critical(
                self, "启动失败",
                f"学习会话启动过程中发生错误。\n\n"
                f"错误类型: {error_type}\n"
                f"错误详情: {str(e)}\n\n"
                f"请尝试：\n"
                f"1. 重新点击\"开始学习\"按钮\n"
                f"2. 检查摄像头连接\n"
                f"3. 重启应用程序"
            )
            self.start_button.setEnabled(True)
            self.start_button.setText("开始学习")
            self.statusBar().showMessage("就绪")
    
    def _on_pause_study(self):
        """暂停/恢复学习"""
        if self.is_paused:
            # 恢复
            self.camera_widget.resume()
            self.status_widget.resume_session()
            self.is_paused = False
            self.pause_button.setText("暂停")
            self.statusBar().showMessage("学习中...")
        else:
            # 暂停
            self.camera_widget.pause()
            self.status_widget.pause_session()
            self.is_paused = True
            self.pause_button.setText("恢复")
            self.statusBar().showMessage("已暂停")
    
    def _on_stop_study(self):
        """结束学习"""
        # 确认对话框
        reply = QMessageBox.question(
            self, "确认",
            "确定要结束本次学习吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 1. 停止摄像头
            self.camera_widget.stop()
            
            # 2. 结束本地学习会话
            try:
                focus_score = self.status_widget.focus_score
                print(f"准备结束会话，专注度: {focus_score}")
                stats = self.session_manager.end_session(focus_score)
                print(f"✓ 本地学习会话已结束: {stats}")
                
                # 验证数据库
                import sqlite3
                db_path = self.session_manager.db.db_path
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM study_sessions WHERE id = ?", (stats['session_id'],))
                session = cursor.fetchone()
                if session:
                    print(f"✓ 数据库验证成功: 会话ID {stats['session_id']} 已保存")
                else:
                    print(f"✗ 数据库验证失败: 会话ID {stats['session_id']} 未找到")
                conn.close()
            except Exception as e:
                print(f"✗ 结束本地会话失败: {str(e)}")
                import traceback
                traceback.print_exc()
                stats = {'duration': 0, 'focus_score': 0, 'session_id': None}
            
            # 3. 同步数据到服务器（关键修复：阻塞式同步，确保完成）
            if self.data_sync_manager:
                print("正在同步数据到服务器...")
                self.statusBar().showMessage("正在同步数据到服务器，请稍候...")
                
                # 显示进度对话框
                from PyQt6.QtWidgets import QProgressDialog
                progress = QProgressDialog("正在同步学习数据到服务器...", None, 0, 0, self)
                progress.setWindowTitle("同步数据")
                progress.setWindowModality(Qt.WindowModality.WindowModal)
                progress.setCancelButton(None)  # 不允许取消
                progress.setMinimumDuration(0)  # 立即显示
                progress.show()
                
                # 强制处理事件，确保对话框显示
                from PyQt6.QtWidgets import QApplication
                QApplication.processEvents()
                
                # 阻塞式同步
                sync_result = self._sync_data_blocking()
                
                progress.close()
                
                if sync_result.get('status') == 'success':
                    print("✓ 数据同步成功")
                    self.statusBar().showMessage("数据同步成功", 3000)
                else:
                    print(f"✗ 数据同步失败: {sync_result.get('message')}")
                    QMessageBox.warning(self, "同步失败", 
                        f"数据同步失败：{sync_result.get('message')}\n\n"
                        "数据已保存到本地，稍后会自动重试同步。")
                    self.statusBar().showMessage("数据已保存到本地", 3000)

            # 3.5 断开WebSocket连接
            self._disconnect_websocket()

            # 4. 结束服务器端会话（在同步之后）
            print("正在结束服务器端会话...")
            self._end_server_session()
            
            # 5. 停止状态组件
            self.status_widget.stop_session()
            
            # Animate status widget with slide effect for session summary
            self.animation_manager.animate_widget(
                self.status_widget,
                AnimationType.SLIDE,
                duration=400
            )
            
            # 6. 停止定时上报
            self.report_timer.stop()
            
            # 7. 停止自动同步定时器
            if self.data_sync_manager:
                self.sync_timer.stop()
            
            # 8. 停止消息轮询定时器
            if self.message_poll_timer.isActive():
                self.message_poll_timer.stop()
                print("✓ 消息轮询已停止")

            # 9. 更新状态
            self.is_studying = False
            self.is_paused = False
            
            # 11. 更新按钮状态
            self.start_button.setEnabled(True)
            self.pause_button.setEnabled(False)
            self.pause_button.setText("暂停")
            self.stop_button.setEnabled(False)
            
            # 12. 更新状态栏
            self.statusBar().showMessage("就绪")
            
            # 13. 刷新今日统计
            self._load_today_stats()
            
            # 14. 显示完成消息
            db_path = self.session_manager.db.db_path
            QMessageBox.information(
                self, "完成",
                f"本次学习已结束，数据已保存。\n\n"
                f"学习时长：{stats['duration']}秒\n"
                f"专注度：{stats['focus_score']:.1f}\n\n"
                f"数据库位置：\n{db_path}"
            )
    
    def _on_view_stats(self):
        """查看统计"""
        # 打开统计窗口
        self._show_statistics()

    def _toggle_object_detection(self):
        """切换物体检测状态"""
        try:
            # 获取当前设置
            settings = self.settings_manager.get_all()
            current_state = settings.get('object_enabled', False)

            # 切换状态
            new_state = not current_state

            # 更新设置
            settings['object_enabled'] = new_state
            self.settings_manager.update(settings, save=True, notify=True)

            # 应用到摄像头组件
            if self.camera_widget:
                self.camera_widget.set_object_detection_enabled(new_state)

            # 更新按钮显示
            self._update_object_detection_button(new_state)

            # 显示状态消息
            if new_state:
                self.statusBar().showMessage("物体检测已启用", 3000)
                print("✓ 物体检测已启用")
            else:
                self.statusBar().showMessage("物体检测已关闭", 3000)
                print("✗ 物体检测已关闭")

        except Exception as e:
            print(f"✗ 切换物体检测状态失败: {e}")
            QMessageBox.warning(
                self, "错误",
                f"切换物体检测状态失败：{str(e)}"
            )
    
    def _on_detection_updated(self, result: dict):
        """检测结果更新"""
        # 更新状态组件
        self.status_widget.update_focus_score(result['focus_score'])
        self.status_widget.update_posture_status(result['status_text'])

        # 保存当前姿态（用于上报）
        self.current_posture = result['status_text']

        # 添加到状态聚合器
        if self.is_studying:
            self.status_aggregator.add_detection_result(result)

        # 处理物体检测结果
        detected_objects = result.get('detected_objects', [])
        phone_detected = result.get('phone_detected', False)

        # 如果有物体检测结果，上传到服务器
        if detected_objects and self.is_studying and self.api_client:
            detection_data = {
                'detected_objects': detected_objects,
                'phone_detected': phone_detected,
                'focus_score': result['focus_score']
            }
            QTimer.singleShot(0, lambda data=detection_data: self._upload_detection_async(data))

        # 实时记录事件到MySQL（如果有异常行为）
        # 只记录medium和high严重度的事件，与Web端统计保持一致
        # 同类事件10秒内不重复记录（节流）
        if result['is_alert'] and result.get('events') and self.is_studying:
            from datetime import datetime
            now = datetime.now()

            if not hasattr(self, '_last_event_times'):
                self._last_event_times = {}

            for event in result['events']:
                severity = event.get('severity', 'low')
                # 跳过low严重度事件，与Web端统计一致
                if severity == 'low':
                    continue

                event_type = event.get('type', 'unknown')

                # 同类事件10秒内不重复记录
                last_time = self._last_event_times.get(event_type)
                if last_time and (now - last_time).total_seconds() < 10:
                    continue
                self._last_event_times[event_type] = now

                event_data = {
                    'event_type': event_type,
                    'severity': severity,
                    'duration': event.get('duration', 0),
                    'timestamp': now.isoformat()
                }

                # 异步调用API记录事件，不阻塞UI
                QTimer.singleShot(0, lambda data=event_data: self._record_event_async(data))

                # 同时记录到本地作为备份
                self.session_manager.record_event(
                    event_type=event_type,
                    severity=severity,
                    duration=event.get('duration', 0),
                    metadata=event.get('metadata')
                )

    def _upload_detection_async(self, detection_data: dict):
        """
        异步上传检测数据到服务器（在独立线程中执行，避免阻塞Qt）

        Args:
            detection_data: 检测数据，包含 detected_objects, phone_detected, focus_score
        """
        import time
        import threading

        if not self.api_client:
            return

        # 获取当前会话ID
        current_session = self.session_manager.get_current_session()
        if not current_session:
            return

        session_id = current_session.get('id')
        if not session_id:
            return

        # 检查上传间隔
        now = time.time()
        if self._last_detection_upload_time and (now - self._last_detection_upload_time) < self._detection_upload_interval:
            return

        # 更新手机检测时长 - 只有检测到手机时才累加
        phone_detected = detection_data.get('phone_detected', False)
        if phone_detected:
            # 累加手机使用时长
            if self._phone_detection_start_time is None:
                self._phone_detection_start_time = now
            self._phone_total_duration += self._detection_upload_interval
        else:
            # 手机未检测到时，记录结束时间但不重置总时长
            # 这样可以正确统计累计使用时间
            pass  # 不重置，只停止累加

        self._last_detection_upload_time = now

        # 在独立线程中执行上传，避免阻塞Qt主线程
        def upload_in_thread():
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self.api_client.upload_detection(
                        session_id=str(session_id),
                        detected_objects=detection_data.get('detected_objects', []),
                        phone_duration=self._phone_total_duration,
                        focus_score=detection_data.get('focus_score', 100.0)
                    )
                )
                if result and result.get('success'):
                    print(f"✓ 检测数据已上传: {detection_data.get('detected_objects', [])}")
            except Exception as e:
                print(f"✗ 上传检测数据失败: {e}")
            finally:
                loop.close()

        thread = threading.Thread(target=upload_in_thread, daemon=True)
        thread.start()

    def _show_camera_settings(self):
        """显示摄像头设置"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QComboBox, QPushButton, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle("摄像头设置")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # 说明文本
        info_label = QLabel(
            "选择要使用的摄像头设备：\n\n"
            "• 索引 0: 通常是内置摄像头或第一个USB摄像头\n"
            "• 索引 1: 第二个摄像头设备（如果有）\n"
            "• 索引 2: 第三个摄像头设备（如果有）\n\n"
            "如果摄像头无法打开，请尝试其他索引。"
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # 摄像头选择
        camera_layout = QHBoxLayout()
        camera_layout.addWidget(QLabel("摄像头索引:"))
        camera_combo = QComboBox()
        camera_combo.addItems(["0 (默认)", "1", "2"])
        camera_combo.setCurrentIndex(self.camera_widget.camera.camera_index)
        camera_layout.addWidget(camera_combo)
        layout.addLayout(camera_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        ok_button = QPushButton("确定")
        cancel_button = QPushButton("取消")
        
        def on_ok():
            new_index = camera_combo.currentIndex()
            if new_index != self.camera_widget.camera.camera_index:
                # 如果正在运行，需要重启摄像头
                was_running = self.camera_widget.is_running
                if was_running:
                    self.camera_widget.stop()
                
                self.camera_widget.camera.camera_index = new_index
                
                if was_running:
                    if not self.camera_widget.start():
                        QMessageBox.warning(
                            self, "警告",
                            f"无法打开摄像头索引 {new_index}，已恢复到默认设置。"
                        )
                        self.camera_widget.camera.camera_index = 0
                        self.camera_widget.start()
                
                self.statusBar().showMessage(f"摄像头已切换到索引 {new_index}", 3000)
            dialog.accept()
        
        ok_button.clicked.connect(on_ok)
        cancel_button.clicked.connect(dialog.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def _show_system_settings(self):
        """显示系统设置窗口"""
        try:
            from ui.settings_window import SettingsWindow
            
            # 如果正在检测，暂停检测（避免专注度继续增加）
            was_running = self.camera_widget.is_running
            if was_running and not self.is_paused:
                self.camera_widget.pause()
                self.status_widget.pause_session()
            
            # 创建设置窗口
            settings_window = SettingsWindow(self.user_info, self)
            
            # 连接设置变更信号
            settings_window.settings_changed.connect(self._on_settings_changed)
            
            # 显示窗口（模态对话框）
            settings_window.exec()
            
            # 恢复检测状态
            if was_running and not self.is_paused:
                self.camera_widget.resume()
                self.status_widget.resume_session()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开设置窗口失败: {str(e)}"
            )
    
    def _on_settings_changed(self, settings: dict):
        """设置变更处理"""
        print(f"设置已更新: {len(settings)} 项")

        # 更新设置管理器
        self.settings_manager.update(settings, save=True, notify=True)

        # 设置会自动通过回调机制应用到各个模块
        # 但为了确保立即生效，手动触发一次应用
        self.settings_applier.apply_all_settings()

        # 处理物体检测设置
        object_detection_enabled = settings.get('object_enabled', False)
        if self.camera_widget:
            self.camera_widget.set_object_detection_enabled(object_detection_enabled)

            # 如果启用物体检测，也更新置信度阈值
            if object_detection_enabled and self.camera_widget.object_detector:
                yolo_confidence = settings.get('yolo_confidence', 50) / 100.0
                self.camera_widget.object_detector.set_confidence_threshold(yolo_confidence)
                print(f"YOLO置信度阈值已更新为: {yolo_confidence}")

        # 更新物体检测按钮状态
        self._update_object_detection_button(object_detection_enabled)

        self.statusBar().showMessage("设置已更新并应用", 3000)
    
    def _load_object_detection_settings(self):
        """加载物体检测设置"""
        try:
            # 从设置管理器获取物体检测设置
            settings = self.settings_manager.get_all()
            object_detection_enabled = settings.get('object_enabled', False)

            if self.camera_widget:
                self.camera_widget.set_object_detection_enabled(object_detection_enabled)
                print(f"物体检测设置已加载: {'启用' if object_detection_enabled else '禁用'}")

                # 如果物体检测器已就绪，也更新置信度阈值
                if self.camera_widget.object_detector:
                    yolo_confidence = settings.get('yolo_confidence', 50) / 100.0
                    self.camera_widget.object_detector.set_confidence_threshold(yolo_confidence)
                    print(f"YOLO置信度阈值: {yolo_confidence}")

            # 更新物体检测按钮状态
            self._update_object_detection_button(object_detection_enabled)

        except Exception as e:
            print(f"✗ 加载物体检测设置失败: {e}")

    def _update_object_detection_button(self, enabled: bool):
        """更新物体检测按钮状态"""
        if enabled:
            self.object_detection_button.setText("关闭物体检测")
            self.object_detection_button.setStyleSheet("""
                QPushButton {
                    background-color: #FF5722;
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    padding: 10px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #E64A19;
                }
            """)
        else:
            self.object_detection_button.setText("启动物体检测")
            self.object_detection_button.setStyleSheet("""
                QPushButton {
                    background-color: #008080;
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    padding: 10px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #006666;
                }
            """)

    def _show_statistics(self):
        """显示统计分析窗口"""
        try:
            from ui.statistics_window import StatisticsWindow
            
            # 创建统计窗口
            self.statistics_window = StatisticsWindow(self.user_info, self)
            
            # Animate statistics window with scale effect
            self.animation_manager.animate_widget(
                self.statistics_window,
                AnimationType.SCALE,
                duration=200
            )
            
            self.statistics_window.show()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开统计窗口失败: {str(e)}"
            )
    
    def _show_behavior_analysis(self):
        """显示异常行为分析窗口"""
        try:
            from ui.behavior_analysis_window import BehaviorAnalysisWindow
            
            # 创建异常行为分析窗口
            self.behavior_analysis_window = BehaviorAnalysisWindow(self.user_info, self)
            self.behavior_analysis_window.show()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开异常行为分析窗口失败: {str(e)}"
            )
    
    def _show_achievements(self):
        """显示学习成就窗口"""
        try:
            from ui.achievement_window import AchievementWindow
            
            # 创建学习成就窗口
            self.achievement_window = AchievementWindow(
                self.session_manager.db,
                self.user_info.get('id'),
                self
            )
            self.achievement_window.show()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开学习成就窗口失败: {str(e)}"
            )
    
    def _show_ai_advisor(self):
        """显示AI智能建议窗口"""
        try:
            from ui.ai_advisor_window import AIAdvisorWindow
            
            # 创建AI智能建议窗口
            self.ai_advisor_window = AIAdvisorWindow(
                self.session_manager.db,
                self.user_info.get('id'),
                self
            )
            self.ai_advisor_window.show()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开AI智能建议窗口失败: {str(e)}"
            )
    
    def _show_data_management(self):
        """显示数据管理对话框"""
        try:
            dialog = DataManagementDialog(self.user_info.get('id'), self)
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开数据管理对话框失败: {str(e)}"
            )
    
    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self, "关于",
            "作业陪伴系统 v0.2.0\n\n"
            "一个智能学习辅助系统，使用计算机视觉和AI\n"
            "监控学生学习状态，提供实时反馈。\n\n"
            "© 2024 作业陪伴系统"
        )
    
    def _toggle_theme(self):
        """切换主题（浅色/深色）"""
        try:
            # Toggle between light and dark themes
            self.theme_manager.toggle_dark_mode()
            
            # 更新焦点指示器以匹配新主题
            is_dark = self.theme_manager.is_dark_mode()
            self.accessibility_manager.apply_focus_indicators_recursive(self, is_dark)
            
            # Show confirmation message
            current_theme = self.theme_manager.current_theme
            theme_name = "深色主题" if current_theme == "dark" else "浅色主题"
            self.statusBar().showMessage(f"已切换到{theme_name}", 2000)
            
        except Exception as e:
            QMessageBox.warning(
                self, "警告",
                f"切换主题失败: {str(e)}"
            )
    
    def _show_messages(self):
        """显示消息对话框"""
        try:
            from ui.message_dialog import MessageDialog
            
            # 获取未读消息
            # TODO: 从服务器获取消息
            messages = []
            
            dialog = MessageDialog(self)
            dialog.set_messages(messages)
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(
                self, "错误",
                f"打开消息对话框失败: {str(e)}"
            )
    
    def _load_today_stats(self):
        """加载今日统计"""
        try:
            stats = self.session_manager.get_today_stats()
            self.status_widget.update_today_stats(
                study_time=stats['total_duration'],
                focus_avg=stats['avg_focus'],
                alert_count=stats['alert_count']
            )
        except Exception as e:
            print(f"加载今日统计失败: {str(e)}")
    
    def _apply_accessibility_features(self):
        """应用可访问性功能"""
        # 启用键盘导航
        self.accessibility_manager.enable_keyboard_navigation(self)
        
        # 应用焦点指示器
        is_dark = self.theme_manager.is_dark_mode()
        self.accessibility_manager.apply_focus_indicators_recursive(self, is_dark)
        
        # 设置可访问性描述
        self.setAccessibleName("作业陪伴系统主窗口")
        self.setAccessibleDescription("学习监控主界面，包含摄像头显示、状态面板和消息面板")

    def closeEvent(self, event):
        """窗口关闭事件"""
        # 停止性能监控
        if hasattr(self, 'performance_monitor'):
            self.performance_monitor.stop_monitoring()
        
        if self.is_studying:
            reply = QMessageBox.question(
                self, "确认",
                "学习会话正在进行中，确定要退出吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.camera_widget.stop()
                # 断开WebSocket连接
                self._disconnect_websocket()
                # 结束服务器端会话
                self._end_server_session()
                self.session_manager.close()
                # 停止定时器
                if self.data_sync_manager:
                    self.sync_timer.stop()
                    self.sync_status_timer.stop()
                if self.message_poll_timer.isActive():
                    self.message_poll_timer.stop()
                event.accept()
            else:
                event.ignore()
        else:
            # 断开WebSocket连接
            self._disconnect_websocket()
            # 结束服务器端会话（如果有）
            self._end_server_session()
            self.session_manager.close()
            # 停止定时器
            if self.data_sync_manager:
                self.sync_timer.stop()
                self.sync_status_timer.stop()
            if self.message_poll_timer.isActive():
                self.message_poll_timer.stop()
            event.accept()
    
    def resizeEvent(self, event):
        """窗口大小改变事件 - 应用响应式布局"""
        super().resizeEvent(event)
        
        # 获取新的窗口宽度
        width = event.size().width()
        
        # 使用防抖应用响应式布局
        self.responsive_layout_manager.apply_layout_debounced(
            self.centralWidget(),
            width
        )
    
    def _end_server_session(self):
        """结束服务器端的会话"""
        if not self.api_client:
            print("✗ API客户端未初始化，跳过服务器端会话结束")
            return
        
        try:
            import asyncio
            # 调用结束会话API
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(
                self.api_client.post("/api/v1/sessions/end", json={})
            )
            loop.close()
            
            if response:
                print(f"✓ 服务器端会话已结束: {response}")
            else:
                print("✗ 结束服务器端会话失败（无响应）")
        except ConnectionRefusedError:
            print("⚠ 服务器未运行，会话数据已保存到本地数据库")
        except Exception as e:
            error_msg = str(e)
            if "ConnectionRefusedError" in error_msg or "拒绝网络连接" in error_msg:
                print("⚠ 服务器未运行，会话数据已保存到本地数据库")
            else:
                print(f"✗ 结束服务器端会话异常: {e}")
                print("⚠ 提示：请确保后端服务器正在运行（python server/run_server.py）")
    
    def _record_event_async(self, event_data: dict):
        """
        异步记录行为事件到MySQL
        
        Args:
            event_data: 事件数据字典，包含event_type, severity, duration, timestamp
        """
        if not self.api_client:
            print("✗ API客户端未初始化，跳过事件记录")
            return
        
        try:
            import asyncio
            # 异步调用事件记录API
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(
                self.api_client.post("/api/v1/sessions/events", json=event_data)
            )
            loop.close()
            
            if response and response.get('status') == 'success':
                print(f"✓ 事件已记录到MySQL: {event_data['event_type']} (严重程度: {event_data['severity']})")
            else:
                print(f"✗ 事件记录失败: {response}")
                # 失败时已经有本地备份，不需要额外处理
        except Exception as e:
            print(f"✗ 记录事件到MySQL异常: {e}")
            # 网络错误或服务器错误，本地备份已经保存，不影响用户体验
    
    # WebSocket相关方法（已移除，改用轮询方案）
    # 保留这些方法的注释版本以供参考
    
    # def _on_ws_state_changed(self, state: str):
    #     """WebSocket状态变更"""
    #     pass
    
    # def _on_ws_message_received(self, message: dict):
    #     """接收到WebSocket消息"""
    #     pass
    
    # def _on_ws_error(self, error: str):
    #     """WebSocket错误"""
    #     pass
    
    # 消息轮询相关方法（替代WebSocket）
    
    def _poll_messages(self):
        """
        轮询未读消息（每5秒执行一次）
        
        这个方法会在后台线程中请求未读消息API，
        如果有新消息，通过信号通知主线程处理。
        """
        if not self.api_client:
            return
        
        import threading
        import asyncio
        
        def poll_async():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                # 请求未读消息
                messages = loop.run_until_complete(
                    self.api_client.get("/api/v1/messages/unread")
                )
                
                if messages and len(messages) > 0:
                    print(f"[消息轮询] 收到 {len(messages)} 条未读消息")
                    # 使用信号通知主线程
                    self.new_messages_signal.emit(messages)
                
            except Exception as e:
                print(f"[消息轮询] 轮询消息失败: {e}")
            finally:
                loop.close()
        
        thread = threading.Thread(target=poll_async, daemon=True)
        thread.start()
    
    @pyqtSlot(list)
    def _handle_new_messages(self, messages: list):
        """
        处理新消息（在主线程中执行）
        
        Args:
            messages: 未读消息列表
        """
        if not messages:
            return
        
        print(f"[处理新消息] 开始处理 {len(messages)} 条消息")
        
        # 收集所有消息ID用于批量标记已读
        message_ids = []
        
        for message in messages:
            try:
                message_id = message.get('id')
                if not message_id:
                    continue
                
                # 检查消息是否已存在（避免重复处理）
                if self._is_message_processed(message_id):
                    print(f"[跳过] 消息 {message_id} 已处理过")
                    # 即使已处理，也要标记为已读（防止重复轮询）
                    message_ids.append(message_id)
                    continue
                
                # 1. 保存消息到本地数据库
                message_data = {
                    'message_id': message_id,
                    'from_user_id': message.get('from_user_id'),
                    'from_nickname': '家长',  # 默认值
                    'content': message.get('content', ''),
                    'message_type': message.get('message_type', 'parent_reminder'),
                    'timestamp': message.get('created_at', '')
                }
                
                result = self.session_manager.db.save_message(message_data)
                if result > 0:
                    print(f"✓ 消息 {message_id} 已保存到本地数据库")
                
                # 2. 添加到消息面板显示（消息面板会自动标记已读）
                if hasattr(self, 'message_panel'):
                    self.message_panel.add_message(message_data)
                    print(f"✓ 消息 {message_id} 已添加到消息面板")
                
                # 3. 显示消息对话框（只显示一次）
                self._show_parent_message_from_poll(message)
                
                # 4. 收集消息ID用于批量标记已读
                message_ids.append(message_id)
                
            except Exception as e:
                print(f"✗ 处理消息 {message.get('id')} 失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 5. 批量标记消息为已读（同步方式，确保完成）
        if message_ids:
            self._mark_messages_as_read_sync(message_ids)
    
    def _show_parent_message_from_poll(self, message: dict):
        """
        显示来自轮询的家长消息
        
        Args:
            message: 消息字典（来自API响应）
        """
        try:
            print(f"[显示消息] 消息ID={message.get('id')}")
            
            content = message.get('content', '')
            from_nickname = '家长'  # 默认值
            
            # 1. 播放提示音
            try:
                if hasattr(self, 'alert_manager') and self.alert_manager:
                    if self.alert_manager.sound_player and self.alert_manager.sound_player.is_available():
                        self.alert_manager.sound_player.play('medium')
                        print("  ✓ 提示音已播放")
            except Exception as e:
                print(f"  ✗ 播放提示音失败: {e}")
            
            # 2. TTS语音播报
            try:
                settings = self.settings_manager.get_all()
                tts_enabled = settings.get('tts_enabled', True)
                
                if tts_enabled:
                    tts_text = f"收到来自{from_nickname}的消息：{content}"
                    
                    if hasattr(self, 'alert_manager') and self.alert_manager:
                        if self.alert_manager.tts and self.alert_manager.tts.is_available():
                            self.alert_manager.tts.speak(tts_text, async_mode=True)
                            print("  ✓ TTS语音已播报")
            except Exception as e:
                print(f"  ✗ TTS播报失败: {e}")
            
            # 3. 显示消息对话框
            try:
                from ui.message_dialog import MessageDialog

                dialog = MessageDialog(self)
                # 连接已读信号
                dialog.message_read.connect(self._handle_message_read)

                dialog.set_messages([{
                    'id': message.get('id', 0),
                    'from_user_id': message.get('from_user_id', 0),
                    'from_username': '',
                    'from_nickname': from_nickname,
                    'content': content,
                    'message_type': message.get('message_type', 'text'),
                    'created_at': message.get('created_at', ''),
                    'is_read': False
                }])

                dialog.exec()
                print("  ✓ 消息对话框已显示")

            except Exception as e:
                print(f"  ✗ 显示消息对话框失败: {e}")
                # 降级处理
                QMessageBox.information(
                    self,
                    f"💌 来自{from_nickname}的消息",
                    content
                )
            
        except Exception as e:
            print(f"✗ 显示消息失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _handle_message_read(self, message_id: int):
        """
        处理消息已读信号

        Args:
            message_id: 消息ID
        """
        try:
            print(f"[标记已读] 消息ID={message_id}")
            self._mark_messages_as_read_sync([message_id])
            print(f"✓ 消息 {message_id} 已标记为已读")
        except Exception as e:
            print(f"✗ 标记消息已读失败: {e}")
            import traceback
            traceback.print_exc()

    def _is_message_processed(self, message_id: int) -> bool:
        """
        检查消息是否已处理
        
        Args:
            message_id: 消息ID
            
        Returns:
            是否已处理
        """
        try:
            import sqlite3
            conn = sqlite3.connect(self.session_manager.db.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM messages WHERE message_id = ?", (message_id,))
            result = cursor.fetchone()
            conn.close()
            return result is not None
        except Exception as e:
            print(f"检查消息是否已处理失败: {e}")
            return False
    
    def _mark_messages_as_read_sync(self, message_ids: list):
        """
        同步标记多条消息为已读（阻塞式，确保完成）
        
        Args:
            message_ids: 消息ID列表
        """
        if not self.api_client or not message_ids:
            return
        
        import asyncio
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # 1. 标记本地数据库为已读
            for msg_id in message_ids:
                self.session_manager.db.mark_message_read(msg_id)
            print(f"✓ 本地数据库已标记 {len(message_ids)} 条消息为已读")
            
            # 2. 调用服务器API批量标记已读
            loop.run_until_complete(
                self.api_client.post(
                    "/api/v1/messages/mark-read",
                    json={"message_ids": message_ids}
                )
            )
            print(f"✓ 服务器已标记 {len(message_ids)} 条消息为已读")
            
        except Exception as e:
            print(f"✗ 标记消息为已读失败: {e}")
        finally:
            loop.close()
    
    # HTTP 心跳已移除 — 数据通过 WebSocket status_update 在 _on_report_timer 中发送

    # 保留旧的WebSocket方法（已注释）以供参考

    def _on_report_timer(self):
        """
        定时上报状态（5秒间隔）— WebSocket 主通道

        包含完整心跳数据（posture_stats, focus_trend 等），
        替代了原来的 HTTP heartbeat 端点。
        """
        if not self.is_studying or self.is_paused:
            return

        aggregated_data = self.status_aggregator.aggregate()

        # 通过WebSocket发送完整实时状态（包含心跳数据）
        if self.ws_connected and aggregated_data:
            import threading
            import asyncio

            # 构建包含完整心跳数据的状态消息
            posture = aggregated_data.get('posture_status', '未检测')
            focus_score = aggregated_data.get('focus_score', 0)

            status_data = {
                "session_id": self.session_manager.current_local_session_id,
                "focus_score": focus_score,
                "current_posture": posture,
                "alert_events": aggregated_data.get('history', {}).get('alert_events', []),
            }

            # 附加心跳级别的详细数据（来自 focus_analyzer）
            if self.camera_widget.focus_analyzer:
                stats = self.camera_widget.focus_analyzer.get_statistics()
                status_data["realtime_focus"] = stats.get('realtime_focus', 0)
                status_data["average_focus"] = stats.get('average_focus', 0)
                status_data["posture_stats"] = stats.get('posture_distribution', {})
                status_data["focus_trend"] = stats.get('focus_trend', [])

            status_msg = {
                "type": "status_update",
                "data": status_data
            }

            def send_ws():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(self.ws_client.send_message(status_msg))
                except Exception as e:
                    print(f"[WS上报] 发送失败: {e}")
                finally:
                    loop.close()

            thread = threading.Thread(target=send_ws, daemon=True)
            thread.start()

        self.status_aggregator.clear_buffer()

        # 每60秒刷新一次今日统计（计数器：60/5=12次）
        self._stats_refresh_counter += 1
        if self._stats_refresh_counter >= 12:
            self._stats_refresh_counter = 0
            self._load_today_stats()

    def _connect_websocket(self):
        """启动WebSocket连接"""
        import threading
        import asyncio

        user_id = self.user_info.get('id')
        token = self.api_client.token  # 从api_client获取token

        if not user_id or not token:
            print("✗ WebSocket连接失败: 缺少user_id或token")
            return

        def ws_connect():
            # 创建新事件循环并保持运行
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                # 连接WebSocket（会启动心跳和接收任务）
                loop.run_until_complete(self.ws_client.connect(user_id, token))

                # 保持事件循环运行，直到连接断开
                # 不要调用 loop.close()，让心跳任务持续运行
                loop.run_forever()
            except Exception as e:
                print(f"✗ WebSocket连接异常: {e}")
            finally:
                # 只在线程退出时关闭循环
                try:
                    loop.close()
                except:
                    pass

        # 保存线程引用，避免被垃圾回收
        self._ws_thread = threading.Thread(target=ws_connect, daemon=True)
        self._ws_thread.start()

    def _disconnect_websocket(self):
        """断开WebSocket连接"""
        import threading
        import asyncio

        def ws_disconnect():
            # 获取WebSocket客户端的事件循环
            if hasattr(self.ws_client, 'loop') and self.ws_client.loop:
                loop = self.ws_client.loop

                # 在事件循环中执行断开
                asyncio.run_coroutine_threadsafe(
                    self.ws_client.disconnect(),
                    loop
                ).result(timeout=5)

                # 停止事件循环
                loop.call_soon_threadsafe(loop.stop)
            else:
                print("⚠ WebSocket事件循环不存在")

        thread = threading.Thread(target=ws_disconnect, daemon=True)
        thread.start()
        thread.join(timeout=5)

    def _on_ws_state_changed(self, state: str):
        """WebSocket状态变更"""
        from api.websocket_client import ConnectionState
        print(f"[WebSocket] 状态变更: {state}")
        self.ws_connected = (state == ConnectionState.CONNECTED.value)

        if self.ws_connected:
            self.heartbeat_indicator.setText("🟢 WS: 已连接")
            self.heartbeat_indicator.setStyleSheet("padding: 0 10px; color: green;")
        elif state == ConnectionState.RECONNECTING.value:
            self.heartbeat_indicator.setText("🟡 WS: 重连中")
            self.heartbeat_indicator.setStyleSheet("padding: 0 10px; color: orange;")
        elif state == ConnectionState.FAILED.value:
            self.heartbeat_indicator.setText("🔴 WS: 连接失败")
            self.heartbeat_indicator.setStyleSheet("padding: 0 10px; color: red;")

    def _on_ws_message_received(self, message: dict):
        """接收到WebSocket消息"""
        msg_type = message.get('type')

        if msg_type == 'alert':
            # 服务器推送的提醒
            alert_msg = message.get('message', '')
            print(f"[WebSocket] 收到提醒: {alert_msg}")
        elif msg_type == 'parent_message':
            # 家长消息 (通过WebSocket推送)
            self._handle_ws_parent_message(message)

    def _on_ws_error(self, error: str):
        """WebSocket错误"""
        print(f"[WebSocket] 错误: {error}")

    def _handle_ws_parent_message(self, message: dict):
        """处理通过WebSocket收到的家长消息"""
        data = message.get('data', {})
        content = data.get('content', '')
        message_id = data.get('id', 0)

        if not content or not message_id:
            print(f"[WebSocket] 家长消息数据不完整: {data}")
            return

        print(f"[WebSocket] 收到家长消息: ID={message_id}, content={content[:20]}...")

        # 构建消息数据结构（统一格式，用于数据库和显示）
        message_data = {
            'message_id': message_id,
            'from_user_id': data.get('from_user_id', 0),
            'from_nickname': data.get('from_nickname', '家长'),
            'content': content,
            'message_type': data.get('message_type', 'text'),
            'timestamp': data.get('timestamp', '')
        }

        # 1. 保存到本地数据库
        try:
            if hasattr(self, 'session_manager') and self.session_manager.db:
                result = self.session_manager.db.save_message(message_data)
                if result > 0:
                    print(f"  ✓ 消息 {message_id} 已保存到本地数据库")
        except Exception as e:
            print(f"  ✗ 保存消息到本地数据库失败: {e}")

        # 2. 显示完整的消息处理流程（包含TTS、提示音、消息对话框）
        try:
            # 构造用于显示的数据（id字段名改为id以匹配_show_parent_message_from_poll格式）
            display_data = {
                'id': message_id,
                'from_user_id': data.get('from_user_id', 0),
                'from_nickname': data.get('from_nickname', '家长'),
                'content': content,
                'message_type': data.get('message_type', 'text'),
                'created_at': data.get('timestamp', '')
            }
            self._show_parent_message_from_poll(display_data)
            print(f"  ✓ 消息 {message_id} 已显示完整流程")

            # 3. 标记消息已读
            self._mark_messages_as_read_sync([message_id])
            print(f"  ✓ 消息 {message_id} 已标记为已读")

            # 4. 刷新消息面板显示（只刷新显示，不重复加载）
            if hasattr(self, 'message_panel'):
                self.message_panel.refresh_display()
                self.message_panel.update_unread_count()
                print(f"  ✓ 消息面板已刷新")

        except Exception as e:
            print(f"  ✗ 显示消息对话框失败: {e}")

    
    # WebSocket方法已移除（改用轮询方案）
    # def _start_websocket_connection(self, token: str):
    #     """启动WebSocket连接（同步方法）"""
    #     try:
    #         import asyncio
    #         import threading
    #         
    #         # 创建新的事件循环在独立线程中运行
    #         def run_async_connect():
    #             loop = asyncio.new_event_loop()
    #             asyncio.set_event_loop(loop)
    #             try:
    #                 loop.run_until_complete(self._connect_websocket(token))
    #             finally:
    #                 loop.close()
    #         
    #         # 在新线程中运行
    #         thread = threading.Thread(target=run_async_connect, daemon=True)
    #         thread.start()
    #         
    #     except Exception as e:
    #         print(f"✗ 启动WebSocket连接失败: {e}")
    
    # WebSocket方法已移除（改用轮询方案）
    # def _connect_websocket_sync(self, token: str) -> bool:
    #     """
    #     同步建立WebSocket连接（阻塞直到连接成功或超时）
    #     
    #     这个方法会阻塞直到WebSocket连接完全建立并注册到服务器，
    #     确保后续的在线状态检测能够正常工作。
    #     
    #     Args:
    #         token: JWT Token
    #         
    #     Returns:
    #         是否连接成功
    #     """
    #     import asyncio
    #     import time
    #     
    #     loop = asyncio.new_event_loop()
    #     asyncio.set_event_loop(loop)
    #     try:
    #         user_id = self.user_info.get('id')
    #         
    #         print(f"[WebSocket连接] 开始连接: user_id={user_id}")
    #         
    #         # 尝试连接
    #         success = loop.run_until_complete(self.ws_client.connect(user_id, token))
    #         
    #         if not success:
    #             print("✗ WebSocket连接失败")
    #             return False
    #         
    #         # 等待连接完全建立（检查is_connected状态）
    #         start_time = time.time()
    #         timeout = 5.0
    #         
    #         print("[WebSocket连接] 等待连接建立...")
    #         while time.time() - start_time < timeout:
    #             if self.ws_client.is_connected():
    #                 elapsed = time.time() - start_time
    #                 print(f"✓ WebSocket连接成功（耗时 {elapsed:.2f}秒）")
    #                 
    #                 # 额外等待0.5秒，确保服务器端已注册连接
    #                 print("[WebSocket连接] 等待服务器注册连接...")
    #                 time.sleep(0.5)
    #                 
    #                 print("✓ WebSocket连接完全建立")
    #                 return True
    #             time.sleep(0.1)
    #         
    #         print(f"✗ WebSocket连接超时（{timeout}秒）")
    #         return False
    #         
    #     except Exception as e:
    #         print(f"✗ WebSocket连接异常: {e}")
    #         import traceback
    #         traceback.print_exc()
    #         return False
    #     finally:
    #         loop.close()
    
    def _sync_data_blocking(self) -> dict:
        """
        阻塞式同步数据（确保同步完成后才返回）
        
        Returns:
            同步结果字典
        """
        import asyncio
        from data.local_db import LocalDatabase
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # 创建独立的数据库连接
            local_db = LocalDatabase()
            self.data_sync_manager.local_db = local_db
            
            # 执行同步
            result = loop.run_until_complete(self.data_sync_manager.sync_all())
            
            # 关闭数据库连接
            local_db.close()
            
            return result
        except Exception as e:
            print(f"✗ 同步数据异常: {e}")
            import traceback
            traceback.print_exc()
            return {'status': 'error', 'message': str(e)}
        finally:
            loop.close()
    
    # WebSocket方法已移除（改用轮询方案）
    # async def _connect_websocket(self, token: str):
    #     """连接WebSocket"""
    #     try:
    #         user_id = self.user_info.get('id')
    #         success = await self.ws_client.connect(user_id, token)
    #         if success:
    #             print("✓ WebSocket连接成功")
    #         else:
    #             print("✗ WebSocket连接失败")
    #     except Exception as e:
    #         print(f"✗ 连接WebSocket时出错: {e}")
    
    # WebSocket方法已移除（改用轮询方案）
    # def _disconnect_websocket(self):
    #     """断开WebSocket连接（同步方法）"""
    #     if not self.ws_client.is_connected():
    #         print("WebSocket未连接，无需断开")
    #         return
    #     
    #     print("开始断开WebSocket连接...")
    #     
    #     import threading
    #     import asyncio
    #     
    #     def run_async_disconnect():
    #         try:
    #             # 创建新的事件循环
    #             loop = asyncio.new_event_loop()
    #             asyncio.set_event_loop(loop)
    #             
    #             # 执行断开操作
    #             loop.run_until_complete(self.ws_client.disconnect())
    #             print("✓ WebSocket已断开")
    #             
    #             # 关闭事件循环
    #             loop.close()
    #         except RuntimeError as e:
    #             if "Event loop is closed" in str(e):
    #                 # 忽略事件循环已关闭的错误
    #                 print("⚠ WebSocket断开时事件循环已关闭（正常）")
    #             else:
    #                 print(f"✗ 断开WebSocket时出错: {e}")
    #         except Exception as e:
    #             print(f"✗ 断开WebSocket时出错: {e}")
    #     
    #     # 在守护线程中运行断开操作
    #     thread = threading.Thread(target=run_async_disconnect, daemon=True)
    #     thread.start()
    #     
    #     # 等待线程完成（最多2秒）
    #     thread.join(timeout=2.0)
    #     
    #     if thread.is_alive():
    #         print("⚠ WebSocket断开超时，但线程将在后台继续")
    
    # 数据同步相关方法
    
    def _auto_sync_data(self):
        """自动同步数据（定时器触发）"""
        # 只在非学习状态时同步，避免影响学习
        if self.is_studying:
            print("学习中，跳过自动同步")
            return
        
        print("开始自动同步数据...")
        self._run_sync_in_thread()
    
    def _sync_on_session_end(self):
        """会话结束时同步数据"""
        print("会话结束，开始同步数据...")
        self.statusBar().showMessage("正在同步数据...", 3000)
        self._run_sync_in_thread()
    
    def _manual_sync(self):
        """手动同步数据"""
        if not self.data_sync_manager:
            QMessageBox.warning(self, "提示", "数据同步功能未初始化")
            return
        
        # 检查是否正在同步
        if self.data_sync_manager.is_syncing:
            QMessageBox.information(self, "提示", "数据同步正在进行中，请稍候...")
            return
        
        # 显示确认对话框
        reply = QMessageBox.question(
            self, "确认",
            "确定要立即同步数据到服务器吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            print("开始手动同步数据...")
            self.statusBar().showMessage("正在同步数据...")
            
            # 禁用同步按钮
            if hasattr(self, 'sync_button'):
                self.sync_button.setEnabled(False)
                self.sync_button.setText("同步中...")
            
            # 在独立线程中运行同步
            self._run_sync_in_thread(show_result=True)
    
    def _run_sync_in_thread(self, show_result=False):
        """在独立线程中运行数据同步"""
        import threading
        import asyncio
        
        def run_async_sync():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                # 在同步线程中创建独立的数据库连接
                from data.local_db import LocalDatabase
                local_db = LocalDatabase()
                
                # 临时设置数据库连接
                self.data_sync_manager.local_db = local_db
                
                result = loop.run_until_complete(self.data_sync_manager.sync_all())
                
                # 关闭数据库连接
                local_db.close()
                
                # 使用信号更新UI
                if show_result:
                    self.sync_result_signal.emit(result)
            except Exception as e:
                print(f"✗ 数据同步失败: {e}")
                import traceback
                traceback.print_exc()
                if show_result:
                    self.sync_error_signal.emit(str(e))
            finally:
                loop.close()
                
                # 恢复同步按钮（使用信号）
                if hasattr(self, 'sync_button') and show_result:
                    self.sync_button_enable_signal.emit()
        
        thread = threading.Thread(target=run_async_sync, daemon=True)
        thread.start()
    
    @pyqtSlot(dict)
    def _show_sync_result(self, result: dict):
        """显示同步结果（在主线程中调用）"""
        if result.get("status") == "success":
            sessions = result.get("sessions", {})
            events = result.get("events", {})
            focus = result.get("focus_records", {})
            
            message = (
                f"数据同步完成！\n\n"
                f"会话: {sessions.get('synced', 0)}/{sessions.get('total', 0)}\n"
                f"事件: {events.get('synced', 0)}/{events.get('total', 0)}\n"
                f"专注度记录: {focus.get('synced', 0)}/{focus.get('total', 0)}"
            )
            
            QMessageBox.information(self, "同步完成", message)
            self.statusBar().showMessage("数据同步完成", 3000)
            self._update_sync_status()  # 刷新未同步条数显示
        else:
            message = result.get("message", "同步失败")
            QMessageBox.warning(self, "同步失败", message)
            self.statusBar().showMessage(f"同步失败: {message}", 5000)
    
    @pyqtSlot(str)
    def _show_sync_error(self, error: str):
        """显示同步错误（在主线程中调用）"""
        QMessageBox.critical(self, "同步错误", f"数据同步时发生错误：\n{error}")
        self.statusBar().showMessage(f"同步错误: {error}", 5000)
    
    @pyqtSlot()
    def _enable_sync_button(self):
        """恢复同步按钮状态（在主线程中调用）"""
        if hasattr(self, 'sync_button'):
            self.sync_button.setEnabled(True)
            self.sync_button.setText("同步数据")
    
    def _update_sync_status(self):
        """更新同步状态显示"""
        if not self.data_sync_manager:
            return
        
        try:
            # 在主线程中创建临时数据库连接来查询状态
            from data.local_db import LocalDatabase
            local_db = LocalDatabase()
            
            # 获取未同步数据统计
            unsynced_sessions = len(local_db.get_unsynced_sessions())
            unsynced_events = len(local_db.get_unsynced_events())
            unsynced_focus = len(local_db.get_unsynced_focus_records())
            total_unsynced = unsynced_sessions + unsynced_events + unsynced_focus
            
            # 关闭临时连接
            local_db.close()
            
            if total_unsynced > 0:
                self.sync_status_label.setText(f"未同步: {total_unsynced} 条")
                self.sync_status_label.setStyleSheet("color: orange; padding: 0 10px;")
            else:
                self.sync_status_label.setText("已同步")
                self.sync_status_label.setStyleSheet("color: green; padding: 0 10px;")
        except Exception as e:
            print(f"更新同步状态失败: {e}")

