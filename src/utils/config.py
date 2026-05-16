"""
配置管理模块
"""

import os
from pathlib import Path


class Config:
    """系统配置类"""
    
    # 项目路径
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    MODELS_DIR = PROJECT_ROOT / "models"
    DATA_DIR = PROJECT_ROOT / "data"
    
    # 摄像头配置
    DEFAULT_CAMERA_INDEX = 0
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    
    # MediaPipe配置
    POSE_MODEL_COMPLEXITY = 1
    POSE_MIN_DETECTION_CONFIDENCE = 0.5
    POSE_MIN_TRACKING_CONFIDENCE = 0.5
    
    FACE_MAX_NUM_FACES = 1
    FACE_REFINE_LANDMARKS = True
    FACE_MIN_DETECTION_CONFIDENCE = 0.5
    FACE_MIN_TRACKING_CONFIDENCE = 0.5
    
    HANDS_MAX_NUM_HANDS = 2
    HANDS_MIN_DETECTION_CONFIDENCE = 0.5
    HANDS_MIN_TRACKING_CONFIDENCE = 0.5
    
    # 姿态检测阈值
    HEAD_DOWN_THRESHOLD = 0.08  # 低头阈值：鼻子Y - 肩膀Y > 0.08
    LAYING_TORSO_THRESHOLD = 0.12  # 趴桌：躯干长度 < 0.12
    LAYING_HEAD_THRESHOLD = 0.12  # 趴桌：低头程度 > 0.12
    
    # 头部姿态阈值
    LOOK_AROUND_YAW_THRESHOLD = 15.0  # 左顾右盼角度阈值（度）
    LOOK_UP_PITCH_THRESHOLD = 18.0  # 抬头看远阈值（度）
    LOOK_DOWN_PITCH_THRESHOLD = -25.0  # 视线离开作业阈值（度）
    
    # 站立/离座检测阈值
    STANDING_HIP_Y_THRESHOLD = 0.35  # 疑似离座：hip_y < 0.35
    STANDING_KNEE_HIP_DIFF = 0.04  # 站立：knee_y - hip_y < 0.04
    
    # 离座检测
    LEAVE_FRAME_THRESHOLD = 30  # 姿态丢失多少帧后判定为离座
    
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

