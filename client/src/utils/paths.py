"""
路径配置模块 - 统一管理所有数据文件路径
"""

from pathlib import Path
import os


def get_data_dir() -> Path:
    """
    获取数据目录路径
    
    优先级：
    1. 环境变量 HOMEWORK_ACCOMPANY_DATA_DIR
    2. 项目根目录下的 data 文件夹（如果存在）
    3. 用户主目录下的 .homework_accompany
    
    Returns:
        Path: 数据目录路径
    """
    # 1. 检查环境变量
    env_data_dir = os.getenv('HOMEWORK_ACCOMPANY_DATA_DIR')
    if env_data_dir:
        data_dir = Path(env_data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir
    
    # 2. 检查项目根目录下的 data 文件夹
    # 从当前文件向上查找项目根目录
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent.parent.parent  # client/src/utils/paths.py -> homework_accompany
    
    project_data_dir = project_root / "data" / "client"
    if project_root.exists() and (project_root / "README.md").exists():
        # 确认这是项目根目录
        project_data_dir.mkdir(parents=True, exist_ok=True)
        return project_data_dir
    
    # 3. 使用用户主目录（兜底方案）
    home_data_dir = Path.home() / ".homework_accompany"
    home_data_dir.mkdir(parents=True, exist_ok=True)
    return home_data_dir


def get_token_file() -> Path:
    """
    获取Token文件路径
    
    Returns:
        Path: Token文件路径
    """
    return get_data_dir() / "token.json"


def get_database_file() -> Path:
    """
    获取本地数据库文件路径
    
    Returns:
        Path: 数据库文件路径
    """
    return get_data_dir() / "local.db"


def get_log_dir() -> Path:
    """
    获取日志目录路径
    
    Returns:
        Path: 日志目录路径
    """
    log_dir = get_data_dir() / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir


def get_cache_dir() -> Path:
    """
    获取缓存目录路径
    
    Returns:
        Path: 缓存目录路径
    """
    cache_dir = get_data_dir() / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


# 打印当前使用的数据目录（用于调试）
if __name__ == "__main__":
    print(f"数据目录: {get_data_dir()}")
    print(f"Token文件: {get_token_file()}")
    print(f"数据库文件: {get_database_file()}")
    print(f"日志目录: {get_log_dir()}")
    print(f"缓存目录: {get_cache_dir()}")
