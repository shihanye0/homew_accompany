"""
调试Token问题
"""

import sys
import os
import json

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.paths import get_token_file
from api.http_client import APIClient

print("=" * 60)
print("Token调试工具")
print("=" * 60)

# 1. 检查Token文件
token_file = get_token_file()
print(f"\n1. Token文件位置: {token_file}")
print(f"   存在: {token_file.exists()}")

if token_file.exists():
    with open(token_file, 'r') as f:
        data = json.load(f)
        token = data.get('access_token', '')
        print(f"   Token长度: {len(token)}")
        print(f"   Token前50字符: {token[:50]}...")
        print(f"   Token后50字符: ...{token[-50:]}")
        
        # 解析Token
        import base64
        try:
            # JWT格式: header.payload.signature
            parts = token.split('.')
            if len(parts) == 3:
                # 解码payload（需要补齐padding）
                payload = parts[1]
                # 添加padding
                padding = 4 - len(payload) % 4
                if padding != 4:
                    payload += '=' * padding
                
                decoded = base64.urlsafe_b64decode(payload)
                payload_data = json.loads(decoded)
                
                print(f"\n   Token内容:")
                print(f"   - sub (username): {payload_data.get('sub')}")
                print(f"   - exp (过期时间): {payload_data.get('exp')}")
                
                # 检查是否过期
                import time
                exp_time = payload_data.get('exp', 0)
                current_time = time.time()
                if exp_time > current_time:
                    remaining = int((exp_time - current_time) / 3600)
                    print(f"   - 状态: ✓ 有效（还剩{remaining}小时）")
                else:
                    print(f"   - 状态: ✗ 已过期")
        except Exception as e:
            print(f"   ✗ 解析Token失败: {e}")
else:
    print(f"   ✗ Token文件不存在")

# 2. 测试APIClient
print(f"\n2. 测试APIClient")
api_client = APIClient()
client_token = api_client.get_token()

if client_token:
    print(f"   APIClient Token: {client_token[:50]}...")
    print(f"   ✓ APIClient成功读取Token")
    
    # 比较两个Token是否一致
    if token_file.exists():
        with open(token_file, 'r') as f:
            file_token = json.load(f).get('access_token', '')
            if client_token == file_token:
                print(f"   ✓ Token一致")
            else:
                print(f"   ✗ Token不一致！")
                print(f"   文件Token: {file_token[:50]}...")
                print(f"   客户端Token: {client_token[:50]}...")
else:
    print(f"   ✗ APIClient未读取到Token")

print("\n" + "=" * 60)
