"""
结构化日志配置
提供JSON格式的结构化日志记录
"""

import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional


class StructuredLogger:
    """结构化日志记录器"""
    
    def __init__(self, name: str):
        """
        初始化日志记录器
        
        Args:
            name: 日志记录器名称
        """
        self.logger = logging.getLogger(name)
    
    def log(self, level: str, message: str, **kwargs):
        """
        记录结构化日志
        
        Args:
            level: 日志级别 (DEBUG/INFO/WARNING/ERROR)
            message: 日志消息
            **kwargs: 额外的上下文信息
        """
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
            **kwargs
        }
        
        log_message = json.dumps(log_data, ensure_ascii=False)
        
        if level == "ERROR":
            self.logger.error(log_message)
        elif level == "WARNING":
            self.logger.warning(log_message)
        elif level == "INFO":
            self.logger.info(log_message)
        else:
            self.logger.debug(log_message)
    
    def debug(self, message: str, **kwargs):
        """记录DEBUG级别日志"""
        self.log("DEBUG", message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """记录INFO级别日志"""
        self.log("INFO", message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """记录WARNING级别日志"""
        self.log("WARNING", message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """记录ERROR级别日志"""
        self.log("ERROR", message, **kwargs)


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None):
    """
    配置日志系统
    
    Args:
        log_level: 日志级别
        log_file: 日志文件路径(可选)
    """
    # 配置根日志记录器
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(message)s',  # 使用简单格式,因为我们使用JSON
        handlers=[]
    )
    
    # 添加控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level.upper()))
    logging.getLogger().addHandler(console_handler)
    
    # 如果指定了日志文件,添加文件处理器
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(getattr(logging, log_level.upper()))
        logging.getLogger().addHandler(file_handler)
