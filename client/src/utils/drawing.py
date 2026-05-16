"""
图像绘制工具模块
用于在图像上绘制状态信息、专注度等

性能优化：使用批量绘制模式，一次BGR→RGB→PIL→绘制→RGB→BGR，
避免每个绘制方法都独立做颜色转换（原来一帧最多6次转换，现在只需2次）。
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from typing import Optional

from utils.config import Config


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

    def draw_all_overlays(self, frame: np.ndarray, status_text: str,
                          is_alert: bool, focus_score: float,
                          alert_message: str = "") -> np.ndarray:
        """
        批量绘制所有叠加层（只做一次颜色转换）

        Args:
            frame: BGR格式图像
            status_text: 状态文本
            is_alert: 是否为警告状态
            focus_score: 专注度得分（0-100）
            alert_message: 警告消息（可选）

        Returns:
            绘制了所有叠加层的图像
        """
        if self.font is None:
            # 无中文字体时用OpenCV逐个绘制（无需PIL转换）
            frame = self._draw_status_cv(frame, status_text, is_alert)
            frame = self._draw_focus_cv(frame, focus_score)
            if alert_message:
                frame = self._draw_alert_cv(frame, alert_message)
            return frame

        # 一次性 BGR → RGB → PIL
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_frame)
        draw = ImageDraw.Draw(pil_img)

        # 绘制状态文本
        status_color = (255, 0, 0) if is_alert else (0, 200, 0)
        text_width = self.font.getlength(status_text)
        draw.rectangle((15, 15, 25 + int(text_width), 70), fill=(0, 0, 0, 120))
        draw.text((20, 25), status_text, font=self.font, fill=status_color)

        # 绘制专注度仪表
        focus_text = f"5min专注度 {focus_score:5.1f}%"
        if focus_score >= Config.FOCUS_EXCELLENT:
            focus_color = Config.COLOR_GREEN
        elif focus_score >= Config.FOCUS_GOOD:
            focus_color = Config.COLOR_YELLOW
        else:
            focus_color = Config.COLOR_RED
        focus_width = self.font.getlength(focus_text)
        start_x = max(10, frame.shape[1] - int(focus_width) - 30)
        draw.rectangle((start_x - 10, 15, frame.shape[1] - 15, 70), fill=(0, 0, 0, 120))
        draw.text((start_x, 25), focus_text, font=self.font, fill=focus_color)

        # 绘制警告横幅
        if alert_message:
            width = frame.shape[1]
            draw.rectangle(
                (20, frame.shape[0] - 80, width - 20, frame.shape[0] - 20),
                fill=(200, 0, 0, 180)
            )
            draw.text(
                (40, frame.shape[0] - 75), alert_message,
                font=self.font, fill=(255, 255, 255)
            )

        # 一次性 PIL → RGB → BGR
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    def draw_all_overlays_rgb(self, frame: np.ndarray, status_text: str,
                              is_alert: bool, focus_score: float,
                              alert_message: str = "") -> np.ndarray:
        """
        批量绘制所有叠加层，直接输出RGB格式（省去display时的BGR→RGB转换）

        Args:
            frame: BGR格式图像
            status_text: 状态文本
            is_alert: 是否为警告状态
            focus_score: 专注度得分（0-100）
            alert_message: 警告消息（可选）

        Returns:
            绘制了所有叠加层的RGB格式图像
        """
        if self.font is None:
            # 无中文字体时用OpenCV绘制后转RGB
            frame = self._draw_status_cv(frame, status_text, is_alert)
            frame = self._draw_focus_cv(frame, focus_score)
            if alert_message:
                frame = self._draw_alert_cv(frame, alert_message)
            return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # 一次性 BGR → RGB → PIL
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_frame)
        draw = ImageDraw.Draw(pil_img)

        # 绘制状态文本
        status_color = (255, 0, 0) if is_alert else (0, 200, 0)
        text_width = self.font.getlength(status_text)
        draw.rectangle((15, 15, 25 + int(text_width), 70), fill=(0, 0, 0, 120))
        draw.text((20, 25), status_text, font=self.font, fill=status_color)

        # 绘制专注度仪表
        focus_text = f"5min专注度 {focus_score:5.1f}%"
        if focus_score >= Config.FOCUS_EXCELLENT:
            focus_color = Config.COLOR_GREEN
        elif focus_score >= Config.FOCUS_GOOD:
            focus_color = Config.COLOR_YELLOW
        else:
            focus_color = Config.COLOR_RED
        focus_width = self.font.getlength(focus_text)
        start_x = max(10, frame.shape[1] - int(focus_width) - 30)
        draw.rectangle((start_x - 10, 15, frame.shape[1] - 15, 70), fill=(0, 0, 0, 120))
        draw.text((start_x, 25), focus_text, font=self.font, fill=focus_color)

        # 绘制警告横幅
        if alert_message:
            width = frame.shape[1]
            draw.rectangle(
                (20, frame.shape[0] - 80, width - 20, frame.shape[0] - 20),
                fill=(200, 0, 0, 180)
            )
            draw.text(
                (40, frame.shape[0] - 75), alert_message,
                font=self.font, fill=(255, 255, 255)
            )

        # 直接返回RGB格式（省去一次RGB→BGR转换）
        return np.array(pil_img)

    # --- OpenCV fallback（无中文字体时使用，零额外转换） ---

    @staticmethod
    def _draw_status_cv(frame: np.ndarray, text: str, is_alert: bool) -> np.ndarray:
        color = (0, 0, 255) if is_alert else (0, 200, 0)
        cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        return frame

    @staticmethod
    def _draw_focus_cv(frame: np.ndarray, score: float) -> np.ndarray:
        text = f"Focus {score:5.1f}%"
        if score >= Config.FOCUS_EXCELLENT:
            color = Config.COLOR_GREEN
        elif score >= Config.FOCUS_GOOD:
            color = Config.COLOR_YELLOW
        else:
            color = Config.COLOR_RED
        cv2.putText(frame, text, (frame.shape[1] - 280, 40),
                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        return frame

    @staticmethod
    def _draw_alert_cv(frame: np.ndarray, message: str) -> np.ndarray:
        cv2.putText(frame, message, (40, frame.shape[0] - 40),
                     cv2.FONT_HERSHEY_SIMPLEX, 1.0, Config.COLOR_RED, 3)
        return frame

    # --- 保留旧接口以兼容其他调用方 ---

    def draw_status_text(self, frame: np.ndarray, text: str, is_alert: bool) -> np.ndarray:
        """在图像上绘制状态文本"""
        color_rgb = (255, 0, 0) if is_alert else (0, 200, 0)
        if self.font is None:
            cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        color_rgb[::-1], 2)
            return frame
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img)
        draw = ImageDraw.Draw(pil_img)
        text_width = self.font.getlength(text)
        draw.rectangle((15, 15, 25 + int(text_width), 70), fill=(0, 0, 0, 120))
        draw.text((20, 25), text, font=self.font, fill=color_rgb)
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    def draw_focus_meter(self, frame: np.ndarray, score: float) -> np.ndarray:
        """在图像上绘制专注度仪表"""
        text = f"5min专注度 {score:5.1f}%"
        if score >= Config.FOCUS_EXCELLENT:
            color = Config.COLOR_GREEN
        elif score >= Config.FOCUS_GOOD:
            color = Config.COLOR_YELLOW
        else:
            color = Config.COLOR_RED
        if self.font is None:
            cv2.putText(frame, text, (frame.shape[1] - 320, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color[::-1], 2)
            return frame
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img)
        draw = ImageDraw.Draw(pil_img)
        text_width = self.font.getlength(text)
        start_x = max(10, frame.shape[1] - int(text_width) - 30)
        draw.rectangle((start_x - 10, 15, frame.shape[1] - 15, 70), fill=(0, 0, 0, 120))
        draw.text((start_x, 25), text, font=self.font, fill=color)
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    def draw_alert_banner(self, frame: np.ndarray, message: str) -> np.ndarray:
        """在图像上绘制警告横幅"""
        if not message:
            return frame
        if self.font is None:
            cv2.putText(frame, message, (40, frame.shape[0] - 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, Config.COLOR_RED[::-1], 3)
            return frame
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
