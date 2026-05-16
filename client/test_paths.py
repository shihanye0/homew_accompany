"""
测试路径配置
"""

import sys
import os

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.paths import get_data_dir, get_token_file, get_database_file, get_log_dir

print("=" * 60)
print("路径配置测试")
print("=" * 60)

print(f"\n数据目录: {get_data_dir()}")
print(f"  - 是否存在: {get_data_dir().exists()}")

print(f"\nToken文件: {get_token_file()}")
print(f"  - 是否存在: {get_token_file().exists()}")

print(f"\n数据库文件: {get_database_file()}")
print(f"  - 是否存在: {get_database_file().exists()}")

print(f"\n日志目录: {get_log_dir()}")
print(f"  - 是否存在: {get_log_dir().exists()}")

print("\n" + "=" * 60)
print("提示：")
print("1. 默认使用项目根目录下的 data/client 文件夹")
print("2. 可以通过环境变量 HOMEWORK_ACCOMPANY_DATA_DIR 自定义")
print("3. 如果都不存在，则使用用户主目录 ~/.homework_accompany")
print("=" * 60)
