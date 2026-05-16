"""
图像绘制工具模块
用于在图像上绘制状态信息、专注度等
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from typing import Optional

from .config import Config


class DrawingUtils:
    """图像绘制工具类"""
    
    def __init__(self):
        """初始化绘制工具"""
        self.font: Optional[ImageFont.FreeTypeFont] = None
        self._load_font()
    
    def _load_font(self):
        """加载字体"""
        font_path = Config.get_font_path()
        if font_path:
            try:
                self.font = ImageFont.truetype(font_path, Config.FONT_SIZE)
            except (OSError, IOError):
                print("警告：未能加载中文字体，将回退为 OpenCV 英文显示。")
                self.font = None
    
    def draw_status_text(self, frame: np.ndarray, text: str, is_alert: bool) -> np.ndarray:
        """
        在图像上绘制状态文本
        
        Args:
            frame: BGR格式图像
            text: 状态文本
            is_alert: 是否为警告状态
            
        Returns:
            绘制了文本的图像
        """
        color_rgb = (255, 0, 0) if is_alert else (0, 200, 0)
        
        if self.font is None:
            # 使用OpenCV默认字体（不支持中文）
            cv2.putText(
                frame, text, (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                color_rgb[::-1], 2
            )
            return frame
        
        # 使用PIL绘制中文
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img)
        draw = ImageDraw.Draw(pil_img)
        text_width = self.font.getlength(text)
        draw.rectangle(
            (15, 15, 25 + int(text_width), 70),
            fill=(0, 0, 0, 120)
        )
        draw.text((20, 25), text, font=self.font, fill=color_rgb)
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    
    def draw_focus_meter(self, frame: np.ndarray, score: float) -> np.ndarray:
        """
        在图像上绘制专注度仪表
        
        Args:
            frame: BGR格式图像
            score: 专注度得分（0-100）
            
        Returns:
            绘制了专注度仪表的图像
        """
        text = f"5min专注度 {score:5.1f}%"
        
        # 根据得分选择颜色
        if score >= Config.FOCUS_EXCELLENT:
            color = Config.COLOR_GREEN
        elif score >= Config.FOCUS_GOOD:
            color = Config.COLOR_YELLOW
        else:
            color = Config.COLOR_RED
        
        if self.font is None:
            cv2.putText(
                frame, text, (frame.shape[1] - 320, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                color[::-1], 2
            )
            return frame
        
        # 使用PIL绘制中文
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img)
        draw = ImageDraw.Draw(pil_img)
        text_width = self.font.getlength(text)
        start_x = max(10, frame.shape[1] - int(text_width) - 30)
        draw.rectangle(
            (start_x - 10, 15, frame.shape[1] - 15, 70),
            fill=(0, 0, 0, 120)
        )
        draw.text((start_x, 25), text, font=self.font, fill=color)
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    
    def draw_alert_banner(self, frame: np.ndarray, message: str) -> np.ndarray:
        """
        在图像上绘制警告横幅
        
        Args:
            frame: BGR格式图像
            message: 警告消息
            
        Returns:
            绘制了警告横幅的图像
        """
        if not message:
            return frame
        
        if self.font is None:
            cv2.putText(
                frame, message, (40, frame.shape[0] - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0,
                Config.COLOR_RED[::-1], 3
            )
            return frame
        
        # 使用PIL绘制中文
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img)
        draw = ImageDraw.Draw(pil_img)
        width = frame.shape[1]
        draw.rectangle(
            (20, frame.shape[0] - 80, width - 20, frame.shape[0] - 20),
            fill=(200, 0, 0, 180)
        )
        draw.text(
            (40, frame.shape[0] - 75), message,
            font=self.font, fill=(255, 255, 255)
        )
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

