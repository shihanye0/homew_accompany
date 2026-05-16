"""
摄像头管理模块
"""

import cv2
import time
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
        try:
            # 先释放旧的摄像头（如果存在）
            if self.cap is not None:
                try:
                    self.cap.release()
                except Exception as e:
                    print(f"释放旧摄像头时出错: {e}")
                self.cap = None
                # 添加50ms延迟，确保OS级别的句柄完全释放
                time.sleep(0.05)
            
            # 打开新的摄像头
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)  # 使用DirectShow后端（Windows）
            
            if not self.cap.isOpened():
                print(f"[ERROR] 无法打开摄像头索引 {self.camera_index}")
                return False
            
            # 设置分辨率
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            # 验证步骤：尝试读取一帧并进行更彻底的有效性检查
            success, frame = self.cap.read()
            if not success or frame is None:
                print(f"[ERROR] 摄像头打开成功但无法读取帧")
                self.cap.release()
                self.cap = None
                return False
            
            # 更彻底的帧有效性检查
            if frame.size == 0 or frame.shape[0] == 0 or frame.shape[1] == 0:
                print(f"[ERROR] 摄像头读取的帧无效（尺寸为0）")
                self.cap.release()
                self.cap = None
                return False
            
            # 检查帧数据类型和通道数
            if len(frame.shape) < 2:
                print(f"[ERROR] 摄像头读取的帧格式无效（维度不足）")
                self.cap.release()
                self.cap = None
                return False
            
            print(f"[OK] 摄像头已打开: 索引={self.camera_index}, 分辨率={self.width}x{self.height}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 打开摄像头时发生异常: {e}")
            # 移除traceback.print_exc()调用，避免句柄错误
            if self.cap is not None:
                try:
                    self.cap.release()
                except:
                    pass
                self.cap = None
            return False
    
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
            try:
                self.cap.release()
                print("[OK] 摄像头资源已释放")
            except Exception as e:
                print(f"[ERROR] 释放摄像头资源时出错: {e}")
            finally:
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
