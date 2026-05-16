"""
启动进度窗口 - 显示初始化进度，优化用户体验
"""

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont


class SplashWindow(QDialog):
    """启动进度窗口"""

    # 信号：初始化完成
    init_complete = pyqtSignal()

    # 初始化步骤定义
    STEPS = [
        ("初始化系统组件...", 10),
        ("连接数据库...", 25),
        ("加载用户设置...", 40),
        ("准备摄像头模块...", 55),
        ("初始化检测器...", 70),
        ("加载今日数据...", 85),
        ("准备就绪...", 100),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        # 设置窗口属性（无边框、居中、顶层）
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setFixedSize(400, 200)
        # 注意：setModal(True) 与 show() 一起使用可能导致问题
        # 这里不设置模态，让它在非模态模式下显示

        # 初始化状态
        self._current_step = 0
        self._init_callback = None

        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)

        # 标题
        title = QLabel("作业陪伴系统")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # 副标题
        subtitle = QLabel("正在启动...")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: gray; padding: 10px;")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #ccc;
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.progress_bar)

        # 状态文本
        self.status_label = QLabel("准备启动...")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #666; font-size: 12px; padding-top: 10px;")
        layout.addWidget(self.status_label)

        layout.addStretch()

        self.setLayout(layout)

        # 设置背景色
        self.setStyleSheet("""
            SplashWindow {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 10px;
            }
        """)

    def set_init_callback(self, callback):
        """
        设置初始化回调函数

        Args:
            callback: 回调函数，会在后台线程中执行
                    回调应该接受一个参数 progress_callback(progress, message)
                    用于更新进度
        """
        self._init_callback = callback

    def start_init(self):
        """开始初始化（异步执行）"""
        if self._init_callback:
            # 使用 QTimer 延迟启动，确保窗口显示后再开始初始化
            QTimer.singleShot(100, self._run_init)

    def _run_init(self):
        """在后台线程执行初始化"""
        import threading

        def init_thread():
            for i, (message, target_progress) in enumerate(self.STEPS):
                # 更新状态
                self._update_progress(i, message)

                # 执行初始化步骤
                if self._init_callback:
                    # 计算当前步骤内的子进度
                    step_start = self.STEPS[i-1][1] if i > 0 else 0
                    step_end = target_progress
                    step_range = step_end - step_start

                    def progress_callback(progress, sub_message=""):
                        # 将子进度映射到步骤进度
                        overall = step_start + int(step_range * progress / 100)
                        self._update_progress(i, message if not sub_message else sub_message, overall)

                    try:
                        self._init_callback(progress_callback)
                    except Exception as e:
                        print(f"初始化步骤 {i} 出错: {e}")

                # 短暂延时，让进度可见（可选）
                import time
                time.sleep(0.1)

            # 初始化完成
            self._update_progress(len(self.STEPS) - 1, "启动完成", 100)
            self._on_init_complete()

        # 在后台线程执行
        thread = threading.Thread(target=init_thread, daemon=True)
        thread.start()

    def _update_progress(self, step_index, message, progress=None):
        """更新进度（在主线程中）"""
        # 使用 QMetaObject.invokeMethod 确保线程安全
        from PyQt6.QtCore import QMetaObject

        # 计算最终 progress 值
        final_progress = progress if progress is not None else self.STEPS[step_index][1]
        print(f"[SplashWindow] _update_progress: step={step_index}, msg={message}, progress={final_progress}")

        QMetaObject.invokeMethod(self, "_update_progress_safe",
                                Qt.ConnectionType.QueuedConnection,
                                final_progress, message)

    def _update_progress_safe(self, progress, message):
        """线程安全的进度更新（修正参数顺序）"""
        print(f"[SplashWindow] _update_progress_safe: progress={progress}, msg={message}")
        self.status_label.setText(message)
        self.progress_bar.setValue(int(progress))

        # 动态更新副标题
        subtitle = self.findChild(QLabel, "subtitle")
        if subtitle:
            progress_text = f"加载中... {progress}%"
            subtitle.setText(progress_text)

    def _on_init_complete(self):
        """初始化完成处理"""
        from PyQt6.QtCore import QMetaObject
        QMetaObject.invokeMethod(self, "_on_init_complete_safe",
                                Qt.ConnectionType.QueuedConnection)

    def _on_init_complete_safe(self):
        """线程安全的完成处理"""
        self.status_label.setText("✓ 启动完成")
        self.progress_bar.setValue(100)

        # 延迟一点再发送完成信号，让用户看到 100%
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(300, lambda: self.init_complete.emit())

    def center_on_screen(self):
        """窗口居中显示"""
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import QTimer

        def do_center():
            screen = QApplication.primaryScreen()
            if screen:
                rect = screen.geometry()
                self.move(
                    (rect.width() - self.width()) // 2,
                    (rect.height() - self.height()) // 2
                )
                print("[SplashWindow] 窗口已居中")
            else:
                # 如果无法获取屏幕信息，将窗口移到默认位置
                self.move(100, 100)
                print("[SplashWindow] 警告：无法获取屏幕信息，使用默认位置")

        # 延迟执行居中操作，确保 QApplication 完全初始化
        QTimer.singleShot(0, do_center)