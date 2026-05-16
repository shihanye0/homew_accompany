"""
网络优化模块
提供批量上传和数据压缩功能，优化网络传输效率
"""

import time
import gzip
import json
import logging
from typing import List, Dict, Any, Optional
from collections import deque
import threading

logger = logging.getLogger(__name__)


class BatchUploader:
    """
    批量上传管理器
    
    将多个小请求合并为一个大请求，减少网络开销。
    支持自动批量上传和手动触发上传。
    """
    
    def __init__(
        self,
        upload_func,
        batch_size: int = 10,
        interval: float = 60.0,
        max_retries: int = 3
    ):
        """
        初始化批量上传器
        
        Args:
            upload_func: 上传函数，接收数据列表作为参数
            batch_size: 批量大小，达到此数量自动上传
            interval: 时间间隔（秒），超过此时间自动上传
            max_retries: 最大重试次数
        """
        self.upload_func = upload_func
        self.batch_size = batch_size
        self.interval = interval
        self.max_retries = max_retries
        
        # 数据缓冲区
        self.buffer = deque()
        self.lock = threading.Lock()
        
        # 时间戳
        self.last_upload_time = time.time()
        
        # 统计信息
        self.total_uploaded = 0
        self.total_failed = 0
        self.upload_count = 0
    
    def add_data(self, data: Dict[str, Any]) -> bool:
        """
        添加数据到缓冲区
        
        Args:
            data: 要上传的数据
            
        Returns:
            是否触发了上传
        """
        with self.lock:
            self.buffer.append(data)
            
            # 检查是否需要上传
            should_upload = (
                len(self.buffer) >= self.batch_size or
                time.time() - self.last_upload_time >= self.interval
            )
            
            if should_upload:
                self._upload()
                return True
            
            return False
    
    def _upload(self) -> bool:
        """
        执行批量上传
        
        Returns:
            是否上传成功
        """
        if not self.buffer:
            return True
        
        # 获取要上传的数据
        data_to_upload = list(self.buffer)
        
        # 尝试上传
        for attempt in range(self.max_retries):
            try:
                self.upload_func(data_to_upload)
                
                # 上传成功，清空缓冲区
                self.buffer.clear()
                self.last_upload_time = time.time()
                
                # 更新统计
                self.total_uploaded += len(data_to_upload)
                self.upload_count += 1
                
                logger.info(f"批量上传成功: {len(data_to_upload)} 条记录")
                return True
                
            except Exception as e:
                logger.warning(f"上传失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                
                if attempt < self.max_retries - 1:
                    # 等待后重试
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    # 最后一次尝试失败
                    self.total_failed += len(data_to_upload)
                    logger.error(f"批量上传失败: {len(data_to_upload)} 条记录")
                    return False
        
        return False
    
    def flush(self) -> bool:
        """
        强制上传缓冲区中的所有数据
        
        Returns:
            是否上传成功
        """
        with self.lock:
            return self._upload()
    
    def get_buffer_size(self) -> int:
        """获取缓冲区大小"""
        return len(self.buffer)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            'buffer_size': len(self.buffer),
            'total_uploaded': self.total_uploaded,
            'total_failed': self.total_failed,
            'upload_count': self.upload_count,
            'last_upload_time': self.last_upload_time
        }


class DataCompressor:
    """
    数据压缩器
    
    使用gzip压缩数据，减少网络传输量。
    """
    
    @staticmethod
    def compress_json(data: Any) -> bytes:
        """
        压缩JSON数据
        
        Args:
            data: 要压缩的数据（可序列化为JSON）
            
        Returns:
            压缩后的字节数据
        """
        try:
            # 序列化为JSON字符串
            json_str = json.dumps(data, ensure_ascii=False)
            
            # 压缩
            compressed = gzip.compress(json_str.encode('utf-8'))
            
            return compressed
            
        except Exception as e:
            logger.error(f"压缩数据失败: {e}")
            raise
    
    @staticmethod
    def decompress_json(compressed_data: bytes) -> Any:
        """
        解压JSON数据
        
        Args:
            compressed_data: 压缩的字节数据
            
        Returns:
            解压后的数据
        """
        try:
            # 解压
            decompressed = gzip.decompress(compressed_data)
            
            # 解析JSON
            json_str = decompressed.decode('utf-8')
            data = json.loads(json_str)
            
            return data
            
        except Exception as e:
            logger.error(f"解压数据失败: {e}")
            raise
    
    @staticmethod
    def should_compress(data: Any, threshold: int = 1024) -> bool:
        """
        判断是否应该压缩数据
        
        Args:
            data: 数据
            threshold: 大小阈值（字节），默认1KB
            
        Returns:
            是否应该压缩
        """
        try:
            json_str = json.dumps(data, ensure_ascii=False)
            size = len(json_str.encode('utf-8'))
            return size >= threshold
        except:
            return False
    
    @staticmethod
    def get_compression_ratio(original_data: Any) -> float:
        """
        获取压缩率
        
        Args:
            original_data: 原始数据
            
        Returns:
            压缩率（0-1），越小表示压缩效果越好
        """
        try:
            json_str = json.dumps(original_data, ensure_ascii=False)
            original_size = len(json_str.encode('utf-8'))
            
            compressed = DataCompressor.compress_json(original_data)
            compressed_size = len(compressed)
            
            ratio = compressed_size / original_size if original_size > 0 else 1.0
            
            return ratio
            
        except Exception as e:
            logger.error(f"计算压缩率失败: {e}")
            return 1.0


class IncrementalUpdater:
    """
    增量更新器
    
    只上传变化的数据，减少网络传输量。
    """
    
    def __init__(self):
        """初始化增量更新器"""
        self.last_data = {}
        self.lock = threading.Lock()
    
    def get_changes(self, key: str, current_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        获取数据变化
        
        Args:
            key: 数据键
            current_data: 当前数据
            
        Returns:
            变化的数据，如果没有变化则返回None
        """
        with self.lock:
            if key not in self.last_data:
                # 第一次，返回全部数据
                self.last_data[key] = current_data.copy()
                return current_data
            
            # 比较变化
            changes = {}
            last = self.last_data[key]
            
            for field, value in current_data.items():
                if field not in last or last[field] != value:
                    changes[field] = value
            
            # 更新缓存
            self.last_data[key] = current_data.copy()
            
            # 如果有变化，返回变化的字段
            if changes:
                return changes
            else:
                return None
    
    def clear(self, key: Optional[str] = None):
        """
        清空缓存
        
        Args:
            key: 要清空的键，如果为None则清空所有
        """
        with self.lock:
            if key is None:
                self.last_data.clear()
            elif key in self.last_data:
                del self.last_data[key]


class NetworkOptimizer:
    """
    网络优化器
    
    综合使用批量上传、数据压缩、增量更新等技术优化网络传输。
    """
    
    def __init__(
        self,
        upload_func,
        enable_compression: bool = True,
        enable_batching: bool = True,
        enable_incremental: bool = True,
        batch_size: int = 10,
        batch_interval: float = 60.0
    ):
        """
        初始化网络优化器
        
        Args:
            upload_func: 上传函数
            enable_compression: 是否启用压缩
            enable_batching: 是否启用批量上传
            enable_incremental: 是否启用增量更新
            batch_size: 批量大小
            batch_interval: 批量间隔
        """
        self.upload_func = upload_func
        self.enable_compression = enable_compression
        self.enable_batching = enable_batching
        self.enable_incremental = enable_incremental
        
        # 初始化组件
        if enable_batching:
            self.batch_uploader = BatchUploader(
                self._upload_batch,
                batch_size=batch_size,
                interval=batch_interval
            )
        
        if enable_incremental:
            self.incremental_updater = IncrementalUpdater()
        
        # 统计信息
        self.total_bytes_sent = 0
        self.total_bytes_saved = 0
    
    def _upload_batch(self, data_list: List[Dict[str, Any]]):
        """
        上传批量数据
        
        Args:
            data_list: 数据列表
        """
        # 准备批量数据
        batch_data = {'items': data_list}
        
        # 压缩（如果启用）
        if self.enable_compression and DataCompressor.should_compress(batch_data):
            compressed = DataCompressor.compress_json(batch_data)
            
            # 更新统计
            original_size = len(json.dumps(batch_data).encode('utf-8'))
            compressed_size = len(compressed)
            self.total_bytes_sent += compressed_size
            self.total_bytes_saved += (original_size - compressed_size)
            
            # 上传压缩数据
            self.upload_func(compressed, compressed=True)
        else:
            # 上传原始数据
            size = len(json.dumps(batch_data).encode('utf-8'))
            self.total_bytes_sent += size
            self.upload_func(batch_data, compressed=False)
    
    def upload(self, key: str, data: Dict[str, Any]):
        """
        上传数据（使用优化策略）
        
        Args:
            key: 数据键
            data: 数据
        """
        # 增量更新（如果启用）
        if self.enable_incremental:
            changes = self.incremental_updater.get_changes(key, data)
            if changes is None:
                # 没有变化，跳过上传
                return
            upload_data = {'key': key, 'changes': changes}
        else:
            upload_data = {'key': key, 'data': data}
        
        # 批量上传（如果启用）
        if self.enable_batching:
            self.batch_uploader.add_data(upload_data)
        else:
            # 直接上传
            self._upload_batch([upload_data])
    
    def flush(self):
        """强制上传所有缓冲数据"""
        if self.enable_batching:
            self.batch_uploader.flush()
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        stats = {
            'total_bytes_sent': self.total_bytes_sent,
            'total_bytes_saved': self.total_bytes_saved,
            'compression_enabled': self.enable_compression,
            'batching_enabled': self.enable_batching,
            'incremental_enabled': self.enable_incremental
        }
        
        if self.enable_batching:
            stats['batch_stats'] = self.batch_uploader.get_statistics()
        
        return stats
