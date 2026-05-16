"""
数据压缩器

提供数据压缩功能，减少网络传输数据量。
"""

import gzip
import json
import logging
from typing import Any, Dict, Union

logger = logging.getLogger(__name__)


class DataCompressor:
    """数据压缩器"""
    
    # 压缩阈值：大于1KB的数据才压缩
    COMPRESSION_THRESHOLD = 1024
    
    @staticmethod
    def compress_json(data: Union[Dict, list]) -> bytes:
        """
        压缩JSON数据
        
        Args:
            data: 要压缩的数据（字典或列表）
            
        Returns:
            bytes: 压缩后的数据
        """
        try:
            # 转换为JSON字符串
            json_str = json.dumps(data, ensure_ascii=False)
            
            # 压缩
            compressed = gzip.compress(json_str.encode('utf-8'))
            
            # 计算压缩率
            original_size = len(json_str.encode('utf-8'))
            compressed_size = len(compressed)
            compression_ratio = (1 - compressed_size / original_size) * 100
            
            logger.debug(
                f"数据压缩: {original_size} -> {compressed_size} 字节 "
                f"(压缩率 {compression_ratio:.1f}%)"
            )
            
            return compressed
            
        except Exception as e:
            logger.error(f"数据压缩失败: {e}")
            raise
    
    @staticmethod
    def decompress_json(compressed_data: bytes) -> Union[Dict, list]:
        """
        解压JSON数据
        
        Args:
            compressed_data: 压缩的数据
            
        Returns:
            Union[Dict, list]: 解压后的数据
        """
        try:
            # 解压
            decompressed = gzip.decompress(compressed_data)
            
            # 解析JSON
            json_str = decompressed.decode('utf-8')
            data = json.loads(json_str)
            
            return data
            
        except Exception as e:
            logger.error(f"数据解压失败: {e}")
            raise
    
    @staticmethod
    def should_compress(data: Union[Dict, list, str, bytes]) -> bool:
        """
        判断是否应该压缩数据
        
        Args:
            data: 要判断的数据
            
        Returns:
            bool: True表示应该压缩
        """
        try:
            # 计算数据大小
            if isinstance(data, (dict, list)):
                size = len(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            elif isinstance(data, str):
                size = len(data.encode('utf-8'))
            elif isinstance(data, bytes):
                size = len(data)
            else:
                return False
            
            # 大于阈值才压缩
            return size > DataCompressor.COMPRESSION_THRESHOLD
            
        except Exception as e:
            logger.error(f"判断是否压缩失败: {e}")
            return False
    
    @staticmethod
    def compress_if_needed(data: Union[Dict, list]) -> tuple[bytes, bool]:
        """
        根据数据大小决定是否压缩
        
        Args:
            data: 要处理的数据
            
        Returns:
            tuple: (处理后的数据, 是否已压缩)
        """
        try:
            # 判断是否需要压缩
            if DataCompressor.should_compress(data):
                compressed = DataCompressor.compress_json(data)
                return compressed, True
            else:
                # 不压缩，直接返回JSON字节
                json_bytes = json.dumps(data, ensure_ascii=False).encode('utf-8')
                return json_bytes, False
                
        except Exception as e:
            logger.error(f"条件压缩失败: {e}")
            # 失败时返回未压缩数据
            json_bytes = json.dumps(data, ensure_ascii=False).encode('utf-8')
            return json_bytes, False
    
    @staticmethod
    def get_compression_stats(
        original_data: Union[Dict, list],
        compressed_data: bytes
    ) -> Dict[str, Any]:
        """
        获取压缩统计信息
        
        Args:
            original_data: 原始数据
            compressed_data: 压缩后的数据
            
        Returns:
            dict: 压缩统计信息
        """
        try:
            original_size = len(
                json.dumps(original_data, ensure_ascii=False).encode('utf-8')
            )
            compressed_size = len(compressed_data)
            compression_ratio = (1 - compressed_size / original_size) * 100
            
            return {
                'original_size': original_size,
                'compressed_size': compressed_size,
                'compression_ratio': compression_ratio,
                'size_reduction': original_size - compressed_size
            }
            
        except Exception as e:
            logger.error(f"获取压缩统计失败: {e}")
            return {}


class HTTPCompressor:
    """HTTP请求/响应压缩器"""
    
    @staticmethod
    def compress_request_body(data: Union[Dict, list]) -> tuple[bytes, Dict[str, str]]:
        """
        压缩HTTP请求体
        
        Args:
            data: 请求数据
            
        Returns:
            tuple: (压缩后的数据, 额外的HTTP头)
        """
        compressed_data, is_compressed = DataCompressor.compress_if_needed(data)
        
        headers = {}
        if is_compressed:
            headers['Content-Encoding'] = 'gzip'
            headers['Content-Type'] = 'application/json'
        else:
            headers['Content-Type'] = 'application/json'
        
        return compressed_data, headers
    
    @staticmethod
    def decompress_response_body(
        data: bytes,
        content_encoding: str = None
    ) -> Union[Dict, list]:
        """
        解压HTTP响应体
        
        Args:
            data: 响应数据
            content_encoding: Content-Encoding头的值
            
        Returns:
            Union[Dict, list]: 解压后的数据
        """
        if content_encoding == 'gzip':
            return DataCompressor.decompress_json(data)
        else:
            # 未压缩，直接解析JSON
            return json.loads(data.decode('utf-8'))
