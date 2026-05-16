"""
摄像头管理模块
"""

import cv2
from typing import Optional, Tuple


class CameraManager:
    """摄像头管理类"""
    
    def __init__(self, camera_index: int = 0, width: int = 640, height: int = 480):
        """
        初始化摄像头管理器
        
        Args:
            camera_index: 摄像头索引
            width: 视频宽度
            height: 视频高度
        """
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.cap: Optional[cv2.VideoCapture] = None
    
    def open(self) -> bool:
        """
        打开摄像头
        
        Returns:
            是否成功打开
        """
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            return False
        
        # 设置分辨率
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        return True
    
    def read(self) -> Tuple[bool, Optional[any]]:
        """
        读取一帧
        
        Returns:
            (是否成功, 帧图像)
        """
        if self.cap is None:
            return False, None
        
        success, frame = self.cap.read()
        return success, frame
    
    def release(self):
        """释放摄像头资源"""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
    
    def is_opened(self) -> bool:
        """检查摄像头是否已打开"""
        return self.cap is not None and self.cap.isOpened()
    
    def set_resolution(self, width: int, height: int):
        """设置分辨率"""
        self.width = width
        self.height = height
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    
    @staticmethod
    def list_available_cameras(max_test: int = 5) -> list:
        """
        列出可用的摄像头
        
        Args:
            max_test: 最多测试多少个索引
            
        Returns:
            可用摄像头索引列表
        """
        available = []
        for i in range(max_test):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available.append(i)
                cap.release()
        return available

