"""
数据迁移脚本 - 从C盘迁移到E盘项目目录
"""

import sys
import os
import shutil
from pathlib import Path

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.paths import get_data_dir, get_token_file, get_database_file

# 旧路径（C盘）
old_data_dir = Path.home() / ".homework_accompany"
old_token_file = old_data_dir / "token.json"
old_db_file = old_data_dir / "local.db"

# 新路径（E盘项目目录）
new_data_dir = get_data_dir()
new_token_file = get_token_file()
new_db_file = get_database_file()

print("=" * 60)
print("数据迁移工具")
print("=" * 60)

print(f"\n旧数据目录: {old_data_dir}")
print(f"新数据目录: {new_data_dir}")

# 检查旧数据是否存在
if not old_data_dir.exists():
    print("\n✓ 旧数据目录不存在，无需迁移")
    sys.exit(0)

print(f"\n发现旧数据目录，开始迁移...")

# 迁移Token文件
if old_token_file.exists():
    print(f"\n迁移Token文件...")
    print(f"  从: {old_token_file}")
    print(f"  到: {new_token_file}")
    shutil.copy2(old_token_file, new_token_file)
    print(f"  ✓ Token文件迁移成功")
else:
    print(f"\n  - Token文件不存在，跳过")

# 迁移数据库文件
if old_db_file.exists():
    print(f"\n迁移数据库文件...")
    print(f"  从: {old_db_file}")
    print(f"  到: {new_db_file}")
    
    # 检查文件大小
    file_size = old_db_file.stat().st_size
    print(f"  文件大小: {file_size} 字节")
    
    shutil.copy2(old_db_file, new_db_file)
    print(f"  ✓ 数据库文件迁移成功")
else:
    print(f"\n  - 数据库文件不存在，跳过")

print("\n" + "=" * 60)
print("迁移完成！")
print("=" * 60)

print("\n提示：")
print("1. 旧数据已保留在C盘，可以手动删除")
print("2. 新数据位于项目目录下，便于管理和备份")
print("3. 重新启动客户端即可使用新路径")
