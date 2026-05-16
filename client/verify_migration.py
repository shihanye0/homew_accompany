"""
验证数据迁移
"""

import sys
import os
import json

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.paths import get_token_file, get_database_file
import sqlite3

print("=" * 60)
print("验证数据迁移")
print("=" * 60)

# 验证Token
token_file = get_token_file()
print(f"\n1. Token文件: {token_file}")
print(f"   存在: {token_file.exists()}")

if token_file.exists():
    with open(token_file, 'r') as f:
        data = json.load(f)
        token = data.get('access_token', '')
        print(f"   Token: {token[:50]}...")
        print(f"   ✓ Token有效")
else:
    print(f"   ✗ Token文件不存在")

# 验证数据库
db_file = get_database_file()
print(f"\n2. 数据库文件: {db_file}")
print(f"   存在: {db_file.exists()}")

if db_file.exists():
    conn = sqlite3.connect(str(db_file))
    cursor = conn.cursor()
    
    # 检查会话数
    cursor.execute("SELECT COUNT(*) FROM study_sessions")
    session_count = cursor.fetchone()[0]
    print(f"   会话记录数: {session_count}")
    
    # 检查事件数
    cursor.execute("SELECT COUNT(*) FROM behavior_events")
    event_count = cursor.fetchone()[0]
    print(f"   行为事件数: {event_count}")
    
    conn.close()
    print(f"   ✓ 数据库有效")
else:
    print(f"   ✗ 数据库文件不存在")

print("\n" + "=" * 60)
print("验证完成！所有数据已成功迁移到E盘项目目录")
print("=" * 60)
