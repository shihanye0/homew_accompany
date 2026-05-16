"""
物体检测模块
使用YOLOv8进行文具和干扰物检测
"""

import cv2
import numpy as np
import time
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import torch

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logging.warning("ultralytics未安装,物体检测功能将不可用")

# 尝试相对导入,如果失败则使用绝对导入
try:
    from ..utils.config import Config
except (ImportError, ValueError):
    from utils.config import Config


# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ObjectDetector:
    """YOLO物体检测器类 - 用于检测文具和干扰物"""

    # 默认类别（会在初始化时根据实际模型更新）
    DEFAULT_REQUIRED_CLASSES = ['pen', 'phone', 'ruler', 'eraser', 'water_bottle']
    DEFAULT_STATIONERY_CLASSES = ['pen', 'ruler', 'eraser', 'water_bottle']
    DEFAULT_DISTRACTION_CLASSES = ['phone']

    def __init__(self, model_path: Optional[str] = None, confidence_threshold: float = 0.5):
        """
        初始化物体检测器

        Args:
            model_path: YOLO模型文件路径(.pt格式),如果为None则使用默认路径
            confidence_threshold: 最小置信度阈值(0.0-1.0)

        Raises:
            RuntimeError: 如果ultralytics未安装
            FileNotFoundError: 如果模型文件不存在
        """
        if not YOLO_AVAILABLE:
            raise RuntimeError("ultralytics库未安装,无法使用物体检测功能")

        # 初始化实例变量（会在_validate_model_classes中更新）
        self.REQUIRED_CLASSES = set(self.DEFAULT_REQUIRED_CLASSES)
        self.STATIONERY_CLASSES = set(self.DEFAULT_STATIONERY_CLASSES)
        self.DISTRACTION_CLASSES = set(self.DEFAULT_DISTRACTION_CLASSES)
        
        # 设置模型路径
        if model_path is None:
            model_path = Config.YOLO_MODEL_PATH

        self.model_path = Path(model_path)

        # 如果新模型不存在，尝试使用旧模型
        if not self.model_path.exists():
            legacy_path = Config.YOLO_MODEL_PATH_LEGACY
            if legacy_path.exists():
                logger.warning(f"新模型 {self.model_path} 不存在，使用旧模型: {legacy_path}")
                self.model_path = legacy_path
            else:
                raise FileNotFoundError(f"模型文件不存在: {self.model_path}，备用模型也不存在: {legacy_path}")
        self.confidence_threshold = confidence_threshold
        
        # 检测GPU可用性
        self.device = self._detect_device()
        logger.info(f"使用设备: {self.device}")
        
        # 加载模型
        self.model = self._load_model()
        
        # 验证模型类别
        self._validate_model_classes()
        
        # 启用的类别(默认全部启用)
        self.enabled_classes = set(self.REQUIRED_CLASSES)
        
        # 性能统计
        self.inference_times = []
        
        logger.info(f"ObjectDetector初始化完成 - 模型: {self.model_path}, 设备: {self.device}")
    
    def _detect_device(self) -> str:
        """
        检测并选择计算设备(GPU或CPU)

        Returns:
            设备字符串: 'cuda' 或 'cpu'
        """
        if torch.cuda.is_available() and Config.YOLO_USE_GPU:
            device = 'cuda'
            gpu_name = torch.cuda.get_device_name(0)
            logger.info(f"检测到GPU: {gpu_name}")

            # 检测GPU是否支持FP16（Half Precision）
            # Maxwell (5.0+) 及更新架构支持FP16
            try:
                gpu_capability = torch.cuda.get_device_capability(0)
                if gpu_capability[0] >= 5.0:
                    self.use_fp16 = True
                    logger.info(f"GPU支持FP16加速 (架构: {gpu_capability[0]}.{gpu_capability[1]})")
                else:
                    self.use_fp16 = False
                    logger.info(f"GPU不支持FP16 (架构: {gpu_capability[0]}.{gpu_capability[1]})")
            except Exception:
                self.use_fp16 = False
        else:
            device = 'cpu'
            self.use_fp16 = False
            if Config.YOLO_USE_GPU:
                logger.warning("配置要求使用GPU但CUDA不可用,将使用CPU")

        return device

    def _load_model(self) -> YOLO:
        """
        加载YOLO模型

        Returns:
            加载的YOLO模型实例

        Raises:
            FileNotFoundError: 如果模型文件不存在
            Exception: 如果模型加载失败
        """
        # 检查模型文件是否存在
        if not self.model_path.exists():
            error_msg = f"模型文件不存在: {self.model_path}"
            logger.error(error_msg)

            # 尝试使用默认模型
            default_model = Config.MODELS_DIR / "yolo_stationery.pt"
            if default_model.exists() and default_model != self.model_path:
                logger.warning(f"尝试使用默认模型: {default_model}")
                self.model_path = default_model
            else:
                raise FileNotFoundError(error_msg)

        try:
            # 加载模型
            logger.info(f"正在加载模型: {self.model_path}")
            model = YOLO(str(self.model_path))

            # 将模型移动到指定设备
            model.to(self.device)

            # 【性能优化】启用FP16半精度加速（仅GPU）
            if self.use_fp16 and self.device == 'cuda':
                model.model.half()  # 将模型转换为FP16
                logger.info("模型已转换为FP16半精度，将获得约2倍推理加速")
            
            logger.info("模型加载成功")
            return model
            
        except Exception as e:
            error_msg = f"模型加载失败: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def _validate_model_classes(self):
        """
        验证并适配模型类别
        支持新5类别模型、旧8类别模型和任意类别的自定义模型
        如果模型缺少某些类别，会自动调整检测范围
        """
        model_classes = self.model.names
        model_class_names = set(model_classes.values())

        # 判断是5类别还是8类别模型
        is_5class = 'eraser' in model_class_names and 'water_bottle' in model_class_names
        is_8class = 'pencil' in model_class_names and 'toy' in model_class_names

        if is_5class:
            # 5类别模型：pen, phone, ruler, eraser, water_bottle
            self.REQUIRED_CLASSES = ['pen', 'phone', 'ruler', 'eraser', 'water_bottle']
            self.STATIONERY_CLASSES = ['pen', 'ruler', 'eraser', 'water_bottle']
            self.DISTRACTION_CLASSES = ['phone']
            logger.info(f"检测到5类别模型: {model_class_names}")
        elif is_8class:
            # 旧8类别模型：pen, pencil, eraser, ruler, book, notebook, phone, toy
            self.REQUIRED_CLASSES = ['pen', 'pencil', 'eraser', 'ruler', 'book', 'notebook', 'phone', 'toy']
            self.STATIONERY_CLASSES = ['pen', 'pencil', 'eraser', 'ruler', 'book', 'notebook']
            self.DISTRACTION_CLASSES = ['phone', 'toy']
            logger.info(f"检测到8类别模型(旧版): {model_class_names}")
        else:
            # 自定义模型：使用模型实际包含的类别
            self.REQUIRED_CLASSES = list(model_class_names)
            # 尝试识别文具和干扰物
            self.STATIONERY_CLASSES = []
            self.DISTRACTION_CLASSES = []
            for cls in model_class_names:
                if cls in ['phone', 'mobile', 'cell phone', 'toy', 'game', '游戏']:
                    self.DISTRACTION_CLASSES.append(cls)
                else:
                    self.STATIONERY_CLASSES.append(cls)
            logger.warning(f"模型类别未知，将使用所有类别: {model_class_names}")
            logger.warning(f"自动识别文具类: {self.STATIONERY_CLASSES}")
            logger.warning(f"自动识别干扰物类: {self.DISTRACTION_CLASSES}")

        # 检查模型是否缺少必需的5类别中的任何一个
        base_required = {'pen', 'phone', 'ruler', 'eraser', 'water_bottle'}
        missing_base = base_required - model_class_names
        if missing_base:
            logger.warning(f"模型缺少部分标准类别: {missing_base}")
            logger.warning(f"模型实际包含的类别: {model_class_names}")
            logger.warning(f"物体检测将使用模型中实际存在的类别")

        # 更新启用的类别为模型中实际存在的类别
        if isinstance(self.REQUIRED_CLASSES, list):
            available_classes = set(self.REQUIRED_CLASSES) & model_class_names
        else:
            available_classes = self.REQUIRED_CLASSES & model_class_names
        self.enabled_classes = set(available_classes)
        logger.info(f"可用检测类别: {self.enabled_classes}")

        logger.info(f"模型类别适配完成")
    
    def detect(self, frame: np.ndarray) -> Dict:
        """
        在图像帧中检测物体
        
        Args:
            frame: BGR格式的图像帧
        
        Returns:
            检测结果字典:
            {
                'detections': [
                    {
                        'class': str,  # 物体类别名称
                        'confidence': float,  # 置信度(0.0-1.0)
                        'bbox': (x1, y1, x2, y2),  # 边界框坐标
                        'category': str  # 'stationery' 或 'distraction'
                    },
                    ...
                ],
                'inference_time': float,  # 推理时间(毫秒)
                'frame_processed': bool  # 是否成功处理
            }
        """
        start_time = time.time()
        
        result = {
            'detections': [],
            'inference_time': 0.0,
            'frame_processed': False
        }
        
        try:
            # 执行推理
            results = self.model(frame, conf=self.confidence_threshold, verbose=False)
            
            # 解析结果
            if results and len(results) > 0:
                result_data = results[0]  # 获取第一个结果(单帧)
                
                # 提取检测结果
                if result_data.boxes is not None and len(result_data.boxes) > 0:
                    boxes = result_data.boxes
                    
                    for box in boxes:
                        # 获取类别ID和名称
                        class_id = int(box.cls[0])
                        class_name = self.model.names[class_id]
                        
                        # 检查是否在启用的类别中
                        if class_name not in self.enabled_classes:
                            continue
                        
                        # 获取置信度
                        confidence = float(box.conf[0])
                        
                        # 获取边界框坐标
                        bbox = box.xyxy[0].cpu().numpy()  # [x1, y1, x2, y2]
                        bbox = tuple(map(int, bbox))
                        
                        # 确定类别(文具或干扰物)
                        category = 'stationery' if class_name in self.STATIONERY_CLASSES else 'distraction'
                        
                        # 添加检测结果
                        detection = {
                            'class': class_name,
                            'confidence': confidence,
                            'bbox': bbox,
                            'category': category
                        }
                        result['detections'].append(detection)
            
            result['frame_processed'] = True
            
        except Exception as e:
            logger.error(f"检测过程出错: {str(e)}")
            result['frame_processed'] = False
        
        # 计算推理时间
        inference_time = (time.time() - start_time) * 1000  # 转换为毫秒
        result['inference_time'] = inference_time
        
        # 记录推理时间用于性能监控
        self.inference_times.append(inference_time)
        if len(self.inference_times) > 100:
            self.inference_times.pop(0)
        
        return result
    
    def set_confidence_threshold(self, threshold: float):
        """
        更新置信度阈值
        
        Args:
            threshold: 新的置信度阈值(0.0-1.0)
        
        Raises:
            ValueError: 如果阈值不在有效范围内
        """
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"置信度阈值必须在0.0-1.0之间,当前值: {threshold}")
        
        self.confidence_threshold = threshold
        logger.info(f"置信度阈值已更新为: {threshold}")
    
    def enable_classes(self, class_names: List[str]):
        """
        启用指定类别的检测
        
        Args:
            class_names: 要启用的类别名称列表
        
        Raises:
            ValueError: 如果类别名称无效
        """
        invalid_classes = set(class_names) - set(self.REQUIRED_CLASSES)
        if invalid_classes:
            raise ValueError(f"无效的类别名称: {invalid_classes}")
        
        self.enabled_classes.update(class_names)
        logger.info(f"已启用类别: {class_names}")
    
    def disable_classes(self, class_names: List[str]):
        """
        禁用指定类别的检测
        
        Args:
            class_names: 要禁用的类别名称列表
        
        Raises:
            ValueError: 如果类别名称无效
        """
        invalid_classes = set(class_names) - set(self.REQUIRED_CLASSES)
        if invalid_classes:
            raise ValueError(f"无效的类别名称: {invalid_classes}")
        
        self.enabled_classes -= set(class_names)
        logger.info(f"已禁用类别: {class_names}")
    
    def get_average_inference_time(self) -> float:
        """
        获取平均推理时间
        
        Returns:
            平均推理时间(毫秒)
        """
        if not self.inference_times:
            return 0.0
        return sum(self.inference_times) / len(self.inference_times)
    
    def close(self):
        """释放资源"""
        logger.info("ObjectDetector资源已释放")
        # YOLO模型会自动管理资源,无需手动释放
