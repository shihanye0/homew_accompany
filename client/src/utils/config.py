"""
配置管理模块
"""

import os
import sys
from pathlib import Path

# 尝试导入资源路径管理（兼容打包后的路径）
try:
    from .bundle_path import get_bundle_path, get_models_dir, is_bundled
except ImportError:
    # 打包后的环境可能无法导入
    def get_bundle_path():
        if hasattr(sys, '_MEIPASS'):
            return Path(sys._MEIPASS)
        return Path(__file__).parent.parent.parent

    def get_models_dir():
        bundle = get_bundle_path()
        if hasattr(sys, '_MEIPASS'):
            return bundle / 'models'
        return bundle / 'models'

    def is_bundled():
        return hasattr(sys, '_MEIPASS')


class Config:
    """系统配置类"""

    # 获取资源根目录（兼容打包后的路径）
    _bundle_root = get_bundle_path()

    # 项目路径 (开发环境)
    if is_bundled():
        # 打包后: _MEIPASS 就是项目根目录
        PROJECT_ROOT = _bundle_root
        MODELS_DIR = _bundle_root / "models"
    else:
        # 开发环境: 从当前文件回溯到项目根目录
        # client/src/utils/config.py -> client/src/utils -> client/src -> client -> E:\homework_accompany
        PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
        MODELS_DIR = PROJECT_ROOT / "client" / "models"
    DATA_DIR = PROJECT_ROOT / "data"
    
    # YOLO物体检测配置 (新5类别版本)
    YOLO_MODEL_PATH = MODELS_DIR / "yolo_stationery_5class.pt"
    YOLO_MODEL_PATH_LEGACY = MODELS_DIR / "yolo_stationery.pt"  # 旧8类别模型
    YOLO_CONFIDENCE_THRESHOLD = 0.5  # 最小置信度阈值
    YOLO_USE_GPU = True  # 自动检测并使用GPU(如果可用)
    YOLO_USE_FP16 = True  # 启用FP16半精度加速（GPU上约2倍加速）

    # 物体检测类别 (新5类别版本)
    # 5类别: pen(笔), phone(手机), ruler(尺子), eraser(橡皮), water_bottle(水杯)
    DETECTION_CLASSES_5 = ['pen', 'phone', 'ruler', 'eraser', 'water_bottle']
    STATIONERY_CLASSES = ['pen', 'ruler', 'eraser', 'water_bottle']  # 文具
    DISTRACTION_CLASSES = ['phone']  # 干扰物
    
    # 检测告警阈值
    DISTRACTION_ALERT_DURATION = 5.0  # 干扰物持续多少秒后告警
    MISSING_ITEM_DURATION = 10.0  # 物品缺失多少秒后告警
    DISTRACTION_CLEAR_DURATION = 3.0  # 干扰物消失多少秒后清除告警
    
    # 物体检测性能设置
    OBJECT_DETECTION_FPS_LIMIT = 10  # 物体检测最大FPS
    OBJECT_DETECTION_SKIP_FRAMES = 2  # 每N帧处理一次
    
    # 摄像头配置
    DEFAULT_CAMERA_INDEX = 0
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    
    # MediaPipe配置
    POSE_MODEL_COMPLEXITY = 0  # 0=Lite, 1=Full, 2=Heavy (使用Lite模式，大幅提升性能)
    POSE_MIN_DETECTION_CONFIDENCE = 0.7  # 提高检测置信度阈值（从0.5提高到0.7）
    POSE_MIN_TRACKING_CONFIDENCE = 0.7  # 提高跟踪置信度阈值（从0.5提高到0.7）
    POSE_ENABLE_SEGMENTATION = False  # 禁用分割以提高性能
    POSE_SMOOTH_LANDMARKS = True  # 启用关键点平滑
    
    FACE_MAX_NUM_FACES = 1
    FACE_REFINE_LANDMARKS = True
    FACE_MIN_DETECTION_CONFIDENCE = 0.7  # 提高检测置信度（从0.5提高到0.7）
    FACE_MIN_TRACKING_CONFIDENCE = 0.7  # 提高跟踪置信度（从0.5提高到0.7）
    
    HANDS_MAX_NUM_HANDS = 2
    HANDS_MIN_DETECTION_CONFIDENCE = 0.7  # 提高检测置信度（从0.5提高到0.7）
    HANDS_MIN_TRACKING_CONFIDENCE = 0.7  # 提高跟踪置信度（从0.5提高到0.7）
    HANDS_STATIC_IMAGE_MODE = False  # 视频模式，提高跟踪稳定性
    
    # 姿态检测阈值（优化后的值）
    HEAD_DOWN_THRESHOLD = 0.10  # 低头阈值：鼻子Y - 肩膀Y > 0.10（从0.08提高，减少误报）
    LAYING_TORSO_THRESHOLD = 0.10  # 趴桌：躯干长度 < 0.10（从0.12降低，更严格）
    LAYING_HEAD_THRESHOLD = 0.15  # 趴桌：低头程度 > 0.15（从0.12提高，更严格）
    
    # 头部姿态阈值（优化后的值）
    LOOK_AROUND_YAW_THRESHOLD = 20.0  # 左顾右盼角度阈值（度）（从15提高到20，减少误报）
    LOOK_UP_PITCH_THRESHOLD = 20.0  # 抬头看远阈值（度）（从18提高到20）
    LOOK_DOWN_PITCH_THRESHOLD = -30.0  # 视线离开作业阈值（度）（从-25降低到-30，更严格）
    
    # 站立/离座检测阈值（优化后的值 - 减少误报）
    STANDING_HIP_Y_THRESHOLD = 0.25  # 疑似离座：hip_y < 0.25（从0.30降低，更严格减少误报）
    STANDING_KNEE_HIP_DIFF = 0.06  # 站立：knee_y - hip_y < 0.06（从0.04提高，减少误报）
    
    # 离座检测（优化后的值 - 减少误报）
    LEAVE_FRAME_THRESHOLD = 90  # 姿态丢失多少帧后判定为离座（从45提高到90，约3秒，减少误报）
    
    # 专注度配置
    FOCUS_WINDOW = 300  # 专注度计算时间窗口（秒），默认5分钟
    FOCUS_EXCELLENT = 80.0  # 优秀专注度阈值（%）
    FOCUS_GOOD = 60.0  # 良好专注度阈值（%）
    
    # 手部行为检测阈值
    HAND_NEAR_FACE_DISTANCE = 0.12  # 手靠近脸部距离阈值
    HAND_NEAR_FACE_Y_OFFSET = 0.02  # 手部Y坐标相对肩膀的偏移
    PHONE_DETECTION_DISTANCE = 0.06  # 疑似玩手机：双手距离 < 0.06
    PHONE_DETECTION_Y_OFFSET = 0.05  # 疑似玩手机：手部Y坐标相对肩膀的偏移
    
    # 字体配置
    FONT_SIZE = 28
    FONT_PATH_WINDOWS = r"C:\Windows\Fonts\msyh.ttc"
    FONT_PATH_LINUX = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    FONT_PATH_MAC = "/System/Library/Fonts/PingFang.ttc"
    
    # 提醒配置
    ALERT_COUNTER_THRESHOLD = 150  # 持续多少帧后发出强提醒
    
    # 颜色配置 (BGR格式用于OpenCV)
    COLOR_GREEN = (0, 200, 0)
    COLOR_YELLOW = (0, 215, 255)
    COLOR_RED = (0, 0, 255)
    COLOR_CYAN = (255, 255, 0)
    COLOR_ORANGE = (0, 165, 255)
    
    @classmethod
    def get_font_path(cls):
        """获取系统字体路径"""
        if os.name == 'nt':  # Windows
            return cls.FONT_PATH_WINDOWS
        elif os.name == 'posix':  # Linux/macOS
            if os.path.exists(cls.FONT_PATH_MAC):
                return cls.FONT_PATH_MAC
            return cls.FONT_PATH_LINUX
        return None
    
    @classmethod
    def ensure_directories(cls):
        """确保必要的目录存在"""
        cls.MODELS_DIR.mkdir(exist_ok=True)
        cls.DATA_DIR.mkdir(exist_ok=True)
