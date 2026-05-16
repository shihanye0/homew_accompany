"""
数据库性能监控模块

监控数据库查询性能,识别慢查询
"""

import time
import logging
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class DatabaseMonitor:
    """数据库性能监控器"""
    
    def __init__(self, slow_query_threshold: float = 1.0):
        """
        初始化数据库监控器
        
        Args:
            slow_query_threshold: 慢查询阈值(秒),超过此时间的查询会被记录
        """
        self.slow_query_threshold = slow_query_threshold
        self.query_stats = []  # 所有查询统计
        self.slow_queries = []  # 慢查询列表
        self.query_count_by_type = defaultdict(int)  # 按类型统计查询次数
        self.total_query_time = 0.0  # 总查询时间
        self.max_query_time = 0.0  # 最长查询时间
        self.max_query_sql = ""  # 最长查询SQL
    
    def log_query(self, query: str, duration: float, query_type: str = "unknown"):
        """
        记录查询
        
        Args:
            query: SQL查询语句
            duration: 查询耗时(秒)
            query_type: 查询类型(select/insert/update/delete)
        """
        # 更新统计
        self.query_count_by_type[query_type] += 1
        self.total_query_time += duration
        
        # 更新最长查询
        if duration > self.max_query_time:
            self.max_query_time = duration
            self.max_query_sql = query[:200]  # 只保留前200个字符
        
        # 记录查询统计
        query_stat = {
            "query": query[:200],  # 只保留前200个字符
            "duration": duration,
            "type": query_type,
            "timestamp": datetime.utcnow()
        }
        self.query_stats.append(query_stat)
        
        # 如果是慢查询,记录并警告
        if duration > self.slow_query_threshold:
            self.slow_queries.append(query_stat)
            logger.warning(
                f"慢查询检测: {query_type.upper()} 查询耗时 {duration:.3f}s "
                f"(阈值: {self.slow_query_threshold}s)\n"
                f"SQL: {query[:200]}..."
            )
    
    def get_stats(self) -> Dict:
        """
        获取监控统计信息
        
        Returns:
            Dict: 包含各项统计指标的字典
        """
        total_queries = sum(self.query_count_by_type.values())
        avg_query_time = self.total_query_time / total_queries if total_queries > 0 else 0
        
        return {
            "total_queries": total_queries,
            "slow_queries": len(self.slow_queries),
            "slow_query_threshold": self.slow_query_threshold,
            "slow_query_rate": len(self.slow_queries) / total_queries if total_queries > 0 else 0,
            "avg_query_time": round(avg_query_time, 3),
            "max_query_time": round(self.max_query_time, 3),
            "max_query_sql": self.max_query_sql,
            "total_query_time": round(self.total_query_time, 3),
            "query_count_by_type": dict(self.query_count_by_type)
        }
    
    def get_slow_queries(self, limit: int = 10) -> List[Dict]:
        """
        获取最近的慢查询列表
        
        Args:
            limit: 返回的最大数量
            
        Returns:
            List[Dict]: 慢查询列表
        """
        # 按时间倒序排序,返回最近的慢查询
        sorted_queries = sorted(
            self.slow_queries,
            key=lambda x: x['timestamp'],
            reverse=True
        )
        
        return [
            {
                "query": q["query"],
                "duration": round(q["duration"], 3),
                "type": q["type"],
                "timestamp": q["timestamp"].isoformat()
            }
            for q in sorted_queries[:limit]
        ]
    
    def reset_stats(self):
        """重置统计信息"""
        self.query_stats = []
        self.slow_queries = []
        self.query_count_by_type = defaultdict(int)
        self.total_query_time = 0.0
        self.max_query_time = 0.0
        self.max_query_sql = ""
        logger.info("数据库监控统计已重置")


# 全局数据库监控器实例
db_monitor = DatabaseMonitor(slow_query_threshold=1.0)


class QueryTimer:
    """查询计时器上下文管理器"""
    
    def __init__(self, query: str, query_type: str = "unknown"):
        """
        初始化查询计时器
        
        Args:
            query: SQL查询语句
            query_type: 查询类型
        """
        self.query = query
        self.query_type = query_type
        self.start_time = None
    
    def __enter__(self):
        """开始计时"""
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """结束计时并记录"""
        if self.start_time:
            duration = time.time() - self.start_time
            db_monitor.log_query(self.query, duration, self.query_type)
        return False


def get_db_monitor() -> DatabaseMonitor:
    """
    获取数据库监控器实例(依赖注入)
    
    Returns:
        DatabaseMonitor: 数据库监控器实例
    """
    return db_monitor
