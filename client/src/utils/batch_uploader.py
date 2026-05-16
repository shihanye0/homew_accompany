"""
批量上传管理器

提供批量上传功能，减少网络请求次数，提高上传效率。
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
import time

logger = logging.getLogger(__name__)


class BatchUploader:
    """批量上传管理器"""
    
    def __init__(
        self,
        batch_size: int = 10,
        interval: int = 60,
        upload_func: Optional[Callable] = None
    ):
        """
        初始化批量上传器
        
        Args:
            batch_size: 批量大小，达到此数量立即上传
            interval: 时间间隔（秒），超过此时间自动上传
            upload_func: 上传函数，接收数据列表并上传
        """
        self.batch_size = batch_size
        self.interval = interval
        self.upload_func = upload_func
        
        self.buffer: List[Dict[str, Any]] = []
        self.last_upload_time = time.time()
        self.upload_count = 0
        self.error_count = 0
        
        self._lock = asyncio.Lock()
    
    async def add_data(self, data: Dict[str, Any]) -> bool:
        """
        添加数据到缓冲区
        
        Args:
            data: 要上传的数据
            
        Returns:
            bool: 是否触发了上传
        """
        async with self._lock:
            self.buffer.append(data)
            
            # 检查是否需要上传
            should_upload = (
                len(self.buffer) >= self.batch_size or
                time.time() - self.last_upload_time >= self.interval
            )
            
            if should_upload:
                await self._upload()
                return True
            
            return False
    
    async def _upload(self) -> bool:
        """
        执行批量上传
        
        Returns:
            bool: 上传是否成功
        """
        if not self.buffer:
            return True
        
        if self.upload_func is None:
            logger.warning("未设置上传函数，无法上传数据")
            return False
        
        try:
            # 复制缓冲区数据
            data_to_upload = self.buffer.copy()
            
            # 执行上传
            logger.info(f"开始批量上传 {len(data_to_upload)} 条数据")
            
            if asyncio.iscoroutinefunction(self.upload_func):
                result = await self.upload_func(data_to_upload)
            else:
                result = self.upload_func(data_to_upload)
            
            # 上传成功，清空缓冲区
            self.buffer.clear()
            self.last_upload_time = time.time()
            self.upload_count += 1
            
            logger.info(f"批量上传成功: {len(data_to_upload)} 条数据")
            return True
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"批量上传失败: {e}")
            
            # 如果缓冲区太大，丢弃一半旧数据
            if len(self.buffer) > self.batch_size * 10:
                discard_count = len(self.buffer) // 2
                self.buffer = self.buffer[discard_count:]
                logger.warning(f"缓冲区过大，丢弃 {discard_count} 条旧数据")
            
            return False
    
    async def flush(self) -> bool:
        """
        强制上传所有缓冲数据
        
        Returns:
            bool: 上传是否成功
        """
        async with self._lock:
            return await self._upload()
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取上传统计信息
        
        Returns:
            dict: 统计信息
        """
        return {
            'buffer_size': len(self.buffer),
            'upload_count': self.upload_count,
            'error_count': self.error_count,
            'last_upload_time': datetime.fromtimestamp(self.last_upload_time).isoformat(),
            'time_since_last_upload': time.time() - self.last_upload_time
        }
    
    def clear_buffer(self):
        """清空缓冲区"""
        self.buffer.clear()
        logger.info("缓冲区已清空")


class StatisticsUploader(BatchUploader):
    """统计数据批量上传器"""
    
    def __init__(self, upload_func: Optional[Callable] = None):
        """
        初始化统计数据上传器
        
        Args:
            upload_func: 上传函数
        """
        # 统计数据每分钟批量上传一次
        super().__init__(
            batch_size=10,
            interval=60,
            upload_func=upload_func
        )


class EventUploader(BatchUploader):
    """事件数据批量上传器"""
    
    def __init__(self, upload_func: Optional[Callable] = None):
        """
        初始化事件数据上传器
        
        Args:
            upload_func: 上传函数
        """
        # 事件数据每10条或30秒批量上传一次
        super().__init__(
            batch_size=10,
            interval=30,
            upload_func=upload_func
        )


class LogUploader(BatchUploader):
    """日志数据批量上传器"""
    
    def __init__(self, upload_func: Optional[Callable] = None):
        """
        初始化日志数据上传器
        
        Args:
            upload_func: 上传函数
        """
        # 日志数据每5分钟批量上传一次
        super().__init__(
            batch_size=50,
            interval=300,
            upload_func=upload_func
        )
