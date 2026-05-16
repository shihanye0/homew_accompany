"""
应用配置模块
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os
import json
import secrets

# 确保在读取任何配置之前加载 .env 文件
from dotenv import load_dotenv
load_dotenv()


def generate_secret_key() -> str:
    """生成安全的随机密钥"""
    return secrets.token_urlsafe(64)


class Settings(BaseSettings):
    """应用配置类"""

    # 应用基础配置
    APP_NAME: str = "作业陪伴系统"
    APP_VERSION: str = "1.0.0"

    # Debug模式：从环境变量读取，默认False
    DEBUG: bool = False

    # 数据库配置
    # MySQL（生产环境）
    # 格式: mysql+pymysql://用户名:密码@主机:端口/数据库名
    DATABASE_URL: str = "mysql+pymysql://root:root@localhost:3306/homework_accompany?charset=utf8mb4"

    # SQLite（开发环境）
    # DATABASE_URL: str = "sqlite:///./homework_accompany.db"

    # 如果使用PostgreSQL，格式如下：
    # DATABASE_URL: str = "postgresql://user:password@localhost/dbname"

    # JWT配置：从环境变量读取 SECRET_KEY，如果未设置则生成随机密钥
    _secret_key: Optional[str] = None

    @property
    def SECRET_KEY(self) -> str:
        if self._secret_key is None:
            env_key = os.environ.get("SECRET_KEY", "")
            if env_key and len(env_key) >= 32:
                self._secret_key = env_key
            else:
                # 生成新的安全密钥
                self._secret_key = generate_secret_key()
                print("警告: 未设置SECRET_KEY环境变量，已生成临时密钥。"
                      "重启后会丢失登录状态，请设置永久的SECRET_KEY环境变量。")
        return self._secret_key

    @SECRET_KEY.setter
    def SECRET_KEY(self, value: str):
        self._secret_key = value

    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

    # CORS配置：从环境变量读取，支持JSON格式列表或逗号分隔的字符串
    # 示例：["http://localhost:3000","http://localhost:5173"] 或 http://localhost:3000,http://localhost:5173
    @property
    def CORS_ORIGINS(self) -> list:
        env_origins = os.environ.get("CORS_ORIGINS", "")
        if env_origins:
            # 首先尝试解析为 JSON 格式的列表
            if env_origins.startswith("["):
                try:
                    return json.loads(env_origins)
                except json.JSONDecodeError:
                    pass
            # 回退到逗号分隔的字符串格式
            return [origin.strip() for origin in env_origins.split(",")]
        # 开发环境默认允许本地开发服务器
        return ["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"]

    # WebSocket配置
    WS_HEARTBEAT_INTERVAL: int = 30  # 心跳间隔（秒）

    # 异步哈希配置
    ENABLE_ASYNC_HASH: bool = True  # 启用异步密码哈希
    ASYNC_HASH_WORKERS: int = 4  # 异步哈希线程池大小

    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None
    REDIS_MAX_CONNECTIONS: int = 50

    # 缓存配置
    CACHE_ENABLED: bool = True
    CACHE_DEFAULT_TTL: int = 300  # 默认5分钟
    CACHE_USER_TTL: int = 300  # 用户信息5分钟
    CACHE_STATS_TTL: int = 60  # 统计数据1分钟
    CACHE_SESSION_TTL: int = 600  # 会话数据10分钟

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # 忽略 .env 中的额外字段


# 创建全局配置实例
settings = Settings()
