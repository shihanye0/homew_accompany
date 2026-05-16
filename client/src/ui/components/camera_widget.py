"""
摄像头显示组件
优化版：将MediaPipe检测移到后台线程，避免UI卡顿
"""

import cv2
import time
import numpy as np
import threading
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap

from utils.camera import CameraManager
from utils.drawing import DrawingUtils
from core.pose_detector import PoseDetector
from core.focus_analyzer import FocusAnalyzer


class ObjectDetectionWorker:
    """
    后台物体检测工作线程
    在独立线程中运行YOLO检测，避免阻塞UI
    """

    def __init__(self, object_detector):
        self._object_detector = object_detector
        self._lock = threading.Lock()
        self._input_frame = None
        self._input_ready = threading.Event()
        self._result = None
        self._running = False
        self._thread = None

    def start(self):
        """启动工作线程"""
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        """停止工作线程"""
        self._running = False
        self._input_ready.set()  # 唤醒线程以便退出
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def submit_frame(self, frame: np.ndarray):
        """提交一帧给后台处理（非阻塞，丢弃旧帧）"""
        with self._lock:
            self._input_frame = frame
        self._input_ready.set()

    def get_result(self):
        """获取最新检测结果（非阻塞）"""
        with self._lock:
            result = self._result
            self._result = None
        return result

    def set_enabled(self, enabled: bool):
        """设置是否启用检测"""
        self._enabled = enabled

    def is_enabled(self) -> bool:
        """检查是否启用"""
        return getattr(self, '_enabled', False)

    def _run(self):
        """工作线程主循环"""
        self._enabled = True
        while self._running:
            # 等待新帧
            self._input_ready.wait(timeout=0.5)
            if not self._running:
                break
            self._input_ready.clear()

            # 取出最新帧
            with self._lock:
                frame = self._input_frame
                self._input_frame = None

            if frame is None or not self._enabled:
                continue

            try:
                detection_result = self._object_detector.detect(frame)
                with self._lock:
                    self._result = detection_result
            except Exception as e:
                print(f"✗ 物体检测错误: {type(e).__name__}: {e}")


class DetectionWorker:
    """
    后台检测工作线程
    在独立线程中运行MediaPipe检测，避免阻塞UI
    """

    def __init__(self, pose_detector: PoseDetector):
        self._pose_detector = pose_detector
        self._lock = threading.Lock()
        self._input_frame = None
        self._input_ready = threading.Event()
        self._result = None
        self._running = False
        self._thread = None

    def start(self):
        """启动工作线程"""
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        """停止工作线程"""
        self._running = False
        self._input_ready.set()  # 唤醒线程以便退出
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def submit_frame(self, frame: np.ndarray):
        """提交一帧给后台处理（非阻塞，丢弃旧帧）"""
        with self._lock:
            self._input_frame = frame
        self._input_ready.set()

    def get_result(self):
        """获取最新检测结果（非阻塞）"""
        with self._lock:
            result = self._result
            self._result = None
        return result

    def _run(self):
        """工作线程主循环"""
        while self._running:
            # 等待新帧
            self._input_ready.wait(timeout=0.5)
            if not self._running:
                break
            self._input_ready.clear()

            # 取出最新帧
            with self._lock:
                frame = self._input_frame
                self._input_frame = None

            if frame is None:
                continue

            try:
                detection_result = self._pose_detector.detect(frame)
                with self._lock:
                    self._result = detection_result
            except Exception as e:
                print(f"✗ 后台检测错误: {type(e).__name__}: {e}")


class CameraWidget(QWidget):
    """摄像头显示组件（优化版：后台线程检测）"""

    # 信号：检测结果更新
    detection_updated = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)

        # 初始化基础组件
        self.camera = CameraManager()
        self.drawing_utils = DrawingUtils()

        # 延迟初始化检测器（避免阻塞UI）
        self.pose_detector = None
        self.focus_analyzer = None
        self.object_detector = None
        self._detection_worker = None
        self._object_detection_worker = None
        self.object_detection_enabled = False  # 物体检测默认关闭
        self._last_object_detection = None    # 缓存最近物体检测结果

        # TTS语音引擎
        self.tts_engine = None
        self.last_tts_time = {}  # 记录每种提醒的最后播报时间
        self.tts_cooldown = 30  # 同一提醒的冷却时间（秒）

        # 状态变量
        self.is_running = False
        self.current_frame = None
        self.detector_error_count = 0  # 检测器错误计数
        self.max_detector_errors = 3   # 最大错误次数

        # 缓存最近一次检测结果，用于绘制
        self._last_detection = None
        self._last_focus_score = 0.0
        self._last_alert_message = ""

        # 帧跳过控制：每N帧提交一次检测
        self._frame_count = 0
        self._detect_every_n = 4  # 每4帧检测一次（有效~7.5fps检测，配合降采样足够流畅）

        # overlay缓存：检测结果未变化时复用上一帧的RGB叠加层
        self._cached_overlay_rgb = None
        self._overlay_status_key = None  # 用于判断overlay是否需要重绘

        # 初始化UI
        self._init_ui()

        # 初始化定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # 视频显示标签
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setStyleSheet("background-color: black; color: white; font-size: 16px;")
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setText("正在初始化摄像头...")

        layout.addWidget(self.video_label)
        self.setLayout(layout)

    def start(self) -> bool:
        """
        启动摄像头和检测（带重试逻辑和两阶段初始化）

        Returns:
            是否成功启动
        """
        # Phase 1: 打开摄像头并验证硬件（带重试逻辑）
        retry_delays = [100, 300, 500]  # 指数退避延迟（毫秒）
        camera_opened = False

        # 显示加载提示
        self.video_label.setText("正在打开摄像头...")

        for attempt, delay_ms in enumerate(retry_delays, 1):
            print(f"尝试打开摄像头 (第{attempt}次)...")

            if self.camera.open():
                # 验证摄像头硬件是否真正可用
                time.sleep(0.05)  # 等待50ms让硬件稳定

                # 尝试读取一帧验证
                success, test_frame = self.camera.read()
                if success and test_frame is not None:
                    print(f"✓ 摄像头硬件验证成功 (第{attempt}次尝试)")
                    camera_opened = True
                    break
                else:
                    print(f"✗ 摄像头硬件验证失败 (第{attempt}次尝试)")
                    self.camera.release()

            # 如果不是最后一次尝试，等待后重试
            if attempt < len(retry_delays):
                print(f"等待 {delay_ms}ms 后重试...")
                time.sleep(delay_ms / 1000.0)

        if not camera_opened:
            print("✗ 摄像头打开失败（已尝试3次）")
            return False

        # Phase 2: 延迟初始化检测器（使用Qt事件循环，避免阻塞）
        print("摄像头已打开，准备初始化检测器...")
        self.video_label.setText("摄像头已打开，等待检测器初始化...")
        self.is_running = True
        self.timer.start(50)  # 约20fps（性能优化：降低帧率减少CPU占用）

        # 延迟200ms初始化检测器，确保Qt事件循环稳定
        QTimer.singleShot(200, self._init_detectors_deferred)

        return True

    def _init_detectors_deferred(self):
        """
        延迟初始化检测器（在Qt事件循环中执行）
        这个方法通过QTimer调用，确保在Qt主线程中执行且不阻塞UI
        """
        # 更新UI提示用户正在初始化
        self.video_label.setText("正在初始化检测器...")
        try:
            print("开始初始化检测器（Qt事件循环中）...")
            self._init_detectors()
            print("✓ 检测器初始化完成")
        except Exception as e:
            error_msg = f"✗ 检测器初始化失败: {type(e).__name__}: {str(e)}"
            print(error_msg)

    def stop(self):
        """停止摄像头和检测"""
        self.is_running = False
        self.timer.stop()

        # 先停止后台检测线程
        if self._detection_worker:
            self._detection_worker.stop()
            self._detection_worker = None

        self.camera.release()
        self.video_label.clear()

        # 关闭并清空检测器
        self._cleanup_detectors()

    def _init_detectors(self):
        """
        初始化检测器（改进的错误检测逻辑）
        区分致命错误和非致命警告
        """
        # 清理旧的检测器
        self._cleanup_detectors()

        # 创建新的检测器
        fatal_error = False

        try:
            print("正在初始化姿态检测器...")
            from core.pose_detector import PoseDetector
            self.pose_detector = PoseDetector()
            print("✓ 姿态检测器初始化完成")

        except ImportError as e:
            print(f"✗ 致命错误：无法导入姿态检测器模块: {e}")
            fatal_error = True
        except Exception as e:
            error_msg = str(e).lower()
            if any(keyword in error_msg for keyword in ['warning', 'deprecated', 'futurewarning']):
                print(f"⚠ 姿态检测器警告（非致命）: {e}")
            else:
                print(f"✗ 致命错误：姿态检测器初始化失败: {e}")
                fatal_error = True

        if not fatal_error:
            try:
                print("正在初始化专注度分析器...")
                from core.focus_analyzer import FocusAnalyzer
                self.focus_analyzer = FocusAnalyzer()
                print("✓ 专注度分析器初始化完成")

            except ImportError as e:
                print(f"✗ 致命错误：无法导入专注度分析器模块: {e}")
                fatal_error = True
            except Exception as e:
                error_msg = str(e).lower()
                if any(keyword in error_msg for keyword in ['warning', 'deprecated', 'futurewarning']):
                    print(f"⚠ 专注度分析器警告（非致命）: {e}")
                else:
                    print(f"✗ 致命错误：专注度分析器初始化失败: {e}")
                    fatal_error = True

        # 初始化TTS引擎（如果还未初始化）
        if self.tts_engine is None:
            try:
                print("正在初始化TTS语音引擎...")
                from alerts.tts_engine import TTSEngine
                self.tts_engine = TTSEngine()
                if self.tts_engine.is_available():
                    print("✓ TTS语音引擎初始化完成")
                else:
                    print("⚠ TTS语音引擎不可用（非致命）")
            except Exception as e:
                print(f"⚠ TTS引擎初始化失败（非致命）: {e}")

        # 启动后台检测线程
        if not fatal_error and self.pose_detector:
            self._detection_worker = DetectionWorker(self.pose_detector)
            self._detection_worker.start()
            print("✓ 后台检测线程已启动")

        # 初始化物体检测器（默认关闭）
        try:
            print("正在初始化物体检测器...")
            from core.object_detector import ObjectDetector
            self.object_detector = ObjectDetector()
            self._object_detection_worker = ObjectDetectionWorker(self.object_detector)
            self._object_detection_worker.start()
            print("✓ 物体检测器初始化完成（默认关闭）")
        except Exception as e:
            print(f"⚠ 物体检测器初始化失败（非致命）: {e}")
            self.object_detector = None
            self._object_detection_worker = None

        # 重置错误计数
        self.detector_error_count = 0

        if fatal_error:
            self._cleanup_detectors()
            raise RuntimeError("检测器初始化遇到致命错误")

    def set_object_detection_enabled(self, enabled: bool):
        """
        设置物体检测是否启用

        Args:
            enabled: 是否启用物体检测
        """
        self.object_detection_enabled = enabled
        if self._object_detection_worker:
            self._object_detection_worker.set_enabled(enabled)
        print(f"物体检测已{'启用' if enabled else '禁用'}")

    def _cleanup_detectors(self):
        """清理检测器资源"""
        # 先停止后台线程
        if self._detection_worker:
            self._detection_worker.stop()
            self._detection_worker = None

        # 停止物体检测线程
        if self._object_detection_worker:
            self._object_detection_worker.stop()
            self._object_detection_worker = None

        if self.object_detector is not None:
            try:
                print("正在关闭物体检测器...")
                self.object_detector.close()
                print("✓ 物体检测器已关闭")
            except Exception as e:
                print(f"✗ 关闭物体检测器时出错: {e}")
            finally:
                self.object_detector = None

        if self.pose_detector is not None:
            try:
                print("正在关闭姿态检测器...")
                self.pose_detector.close()
                print("✓ 姿态检测器已关闭")
            except Exception as e:
                print(f"✗ 关闭姿态检测器时出错: {e}")
            finally:
                self.pose_detector = None

        if self.focus_analyzer is not None:
            try:
                print("✓ 专注度分析器已清理")
            except Exception as e:
                print(f"✗ 清理专注度分析器时出错: {e}")
            finally:
                self.focus_analyzer = None

    def pause(self):
        """暂停检测（保持摄像头开启）"""
        self.is_running = False
        self.timer.stop()

    def resume(self):
        """恢复检测"""
        if self.camera.is_opened():
            self.is_running = True
            self.timer.start(50)  # 约20fps（性能优化：降低帧率减少CPU占用）

    def _update_frame(self):
        """
        更新帧（优化版）
        - 每帧都读取摄像头并显示（保持流畅）
        - 每N帧提交一次给后台线程检测
        - 非阻塞地获取后台检测结果
        """
        if not self.is_running:
            return

        try:
            success, frame = self.camera.read()
            if not success:
                return

            # 水平翻转（镜像效果）
            frame = cv2.flip(frame, 1)
            self.current_frame = frame

            # 检测器未就绪时只显示画面（带有加载提示）
            if self.pose_detector is None or self.focus_analyzer is None:
                # 如果视频标签还显示文字（还没开始显示视频），显示加载画面
                if not self.video_label.pixmap() or self.video_label.text():
                    self._display_frame(frame)
                else:
                    self._display_frame(frame)
                return

            # 帧计数，每N帧提交一次检测
            self._frame_count += 1
            if self._detection_worker and self._frame_count % self._detect_every_n == 0:
                self._detection_worker.submit_frame(frame.copy())

            # 物体检测：提交帧（如果启用）
            if self.object_detection_enabled and self._object_detection_worker:
                # 每隔几帧提交一次物体检测（物体检测较慢）
                if self._frame_count % 10 == 0:
                    self._object_detection_worker.submit_frame(frame.copy())

            # 非阻塞获取物体检测结果
            if self._object_detection_worker and self.object_detection_enabled:
                obj_result = self._object_detection_worker.get_result()
                if obj_result is not None:
                    self._last_object_detection = obj_result

            # 非阻塞获取后台检测结果
            if self._detection_worker:
                result = self._detection_worker.get_result()
                if result is not None:
                    self._last_detection = result
                    # 更新专注度分析（轻量操作，在主线程执行）
                    self.focus_analyzer.update(result['status'])
                    self._last_focus_score = self.focus_analyzer.get_focus_score()
                    self._last_alert_message = self.focus_analyzer.get_strong_alert()

                    # 获取物体检测结果
                    obj_detections = []
                    phone_detected = False
                    if self._last_object_detection and self._last_object_detection.get('frame_processed'):
                        for det in self._last_object_detection.get('detections', []):
                            obj_detections.append(det['class'])
                            if det['class'] == 'phone':
                                phone_detected = True

                    # 发送检测结果信号（包含物体检测）
                    status_text = result['status_text']
                    is_alert = result['is_alert']
                    self.detection_updated.emit({
                        'status': result['status'],
                        'status_text': status_text,
                        'is_alert': is_alert,
                        'focus_score': self._last_focus_score,
                        'alert_message': self._last_alert_message,
                        'events': result.get('events', []),
                        'face_complete': result.get('face_complete', True),
                        'face_completeness': result.get('face_completeness', 1.0),
                        'detected_objects': obj_detections,
                        'phone_detected': phone_detected
                    })

                    # 触发TTS语音提醒
                    if result.get('face_complete') == False:
                        completeness = result.get('face_completeness', 0) * 100
                        self._trigger_tts_alert(
                            'face_incomplete',
                            f"请调整位置，确保人脸完整。当前完整度{completeness:.0f}%"
                        )

                    for event in result.get('events', []):
                        event_type = event.get('type')
                        if event_type == 'head_down':
                            self._trigger_tts_alert('head_down', "请抬起头，保持正确坐姿")
                        elif event_type == 'laying':
                            self._trigger_tts_alert('laying', "请不要趴在桌子上")
                        elif event_type == 'leave_seat':
                            self._trigger_tts_alert('leave_seat', "检测到离开座位")
                        elif event_type == 'phone_usage':
                            self._trigger_tts_alert('phone_usage', "请专心学习，不要玩手机")

                    # 物体检测告警（手机）
                    if phone_detected and self.object_detection_enabled:
                        self._trigger_tts_alert('phone_detected', "检测到手机，请专心学习")

                    # 重置错误计数
                    self.detector_error_count = 0

            # 使用缓存的检测结果绘制叠加层
            detection = self._last_detection
            if detection:
                if detection['pose_landmarks']:
                    self.pose_detector.draw_landmarks(
                        frame,
                        detection['pose_results'],
                        detection['hands_results']
                    )

                # 绘制物体检测框（如果启用）
                if self.object_detection_enabled and self._last_object_detection:
                    self._draw_object_detections(frame, self._last_object_detection)

                # 判断overlay是否需要重绘（状态文本或专注度变化时才重绘）
                current_key = (detection['status_text'], detection['is_alert'],
                               round(self._last_focus_score, 1), self._last_alert_message)
                if current_key != self._overlay_status_key:
                    # 状态变化，重新绘制overlay（输出RGB格式，省去display时的转换）
                    self._cached_overlay_rgb = self.drawing_utils.draw_all_overlays_rgb(
                        frame,
                        detection['status_text'],
                        detection['is_alert'],
                        self._last_focus_score,
                        self._last_alert_message
                    )
                    self._overlay_status_key = current_key
                    # 直接显示RGB帧
                    self._display_frame_rgb(self._cached_overlay_rgb)
                    return
                elif self._cached_overlay_rgb is not None:
                    # 状态未变化但画面在动，重绘骨骼点后用RGB输出
                    rgb_frame = self.drawing_utils.draw_all_overlays_rgb(
                        frame,
                        detection['status_text'],
                        detection['is_alert'],
                        self._last_focus_score,
                        self._last_alert_message
                    )
                    self._display_frame_rgb(rgb_frame)
                    return

            # 无检测结果时直接显示原始帧
            self._display_frame(frame)

        except Exception as e:
            error_msg = f"✗ 处理帧时出错: {type(e).__name__}: {str(e)}"
            print(error_msg)

    def _display_frame(self, frame: np.ndarray):
        """显示帧到标签（BGR输入，需要转换）"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self._display_frame_rgb(rgb_frame)

    def _display_frame_rgb(self, rgb_frame: np.ndarray):
        """显示RGB帧到标签（无需颜色转换，性能最优路径）"""
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)

        label_size = self.video_label.size()
        scaled_pixmap = QPixmap.fromImage(qt_image).scaled(
            label_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        )
        self.video_label.setPixmap(scaled_pixmap)

    def _trigger_tts_alert(self, alert_type: str, message: str):
        """
        触发TTS语音提醒

        Args:
            alert_type: 提醒类型（用于冷却控制）
            message: 提醒消息
        """
        if not self.tts_engine or not self.tts_engine.is_available():
            return

        current_time = time.time()

        # 检查冷却时间
        last_time = self.last_tts_time.get(alert_type, 0)
        if current_time - last_time < self.tts_cooldown:
            return

        # 播报提醒
        self.tts_engine.speak(message, async_mode=True)

        # 更新最后播报时间
        self.last_tts_time[alert_type] = current_time
        print(f"🔊 TTS提醒: {message}")

    def _draw_object_detections(self, frame: np.ndarray, detection_result: dict):
        """
        在帧上绘制物体检测框

        Args:
            frame: 视频帧（BGR格式）
            detection_result: 物体检测结果
        """
        try:
            # 定义颜色 (BGR格式)
            colors = {
                'phone': (0, 0, 255),      # 红色 - 手机（重点告警）
                'pen': (255, 0, 0),        # 蓝色 - 笔
                'ruler': (0, 255, 0),     # 绿色 - 尺子
                'eraser': (255, 255, 0),  # 青色 - 橡皮
                'water_bottle': (0, 255, 255)  # 黄色 - 水杯
            }

            for detection in detection_result.get('detections', []):
                class_name = detection['class']
                bbox = detection['bbox']
                confidence = detection['confidence']

                # 获取颜色
                color = colors.get(class_name, (128, 128, 128))

                # 绘制边界框
                x1, y1, x2, y2 = bbox
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                # 绘制标签背景
                label = f"{class_name}: {confidence:.2f}"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.rectangle(frame, (x1, y1 - label_size[1] - 4), (x1 + label_size[0], y1), color, -1)

                # 绘制标签文字
                cv2.putText(frame, label, (x1, y1 - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        except Exception as e:
            print(f"✗ 绘制物体检测框出错: {e}")

    def capture_screenshot(self) -> np.ndarray:
        """
        截取当前帧

        Returns:
            当前帧图像的副本
        """
        if self.current_frame is not None:
            return self.current_frame.copy()
        return None
