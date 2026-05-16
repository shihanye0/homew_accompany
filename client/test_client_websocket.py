"""
测试客户端WebSocket连接流程
"""

import sys
import os
import asyncio

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api.http_client import APIClient
from api.websocket_client import WebSocketClient

async def test_client_websocket():
    """测试客户端WebSocket连接"""
    
    print("=" * 60)
    print("客户端WebSocket连接测试")
    print("=" * 60)
    
    # 1. 创建API客户端
    print("\n1. 创建API客户端...")
    api_client = APIClient()
    
    # 2. 检查Token
    token = api_client.get_token()
    if not token:
        print("✗ 未找到Token，请先登录")
        return
    
    print(f"✓ Token: {token[:50]}...")
    
    # 3. 获取用户信息
    print("\n2. 获取用户信息...")
    try:
        user_info = await api_client.get_current_user()
        user_id = user_info.get('id')
        username = user_info.get('username')
        print(f"✓ 用户: {username} (ID={user_id})")
    except Exception as e:
        print(f"✗ 获取用户信息失败: {e}")
        return
    
    # 4. 创建WebSocket客户端
    print("\n3. 创建WebSocket客户端...")
    ws_client = WebSocketClient()
    
    # 5. 连接WebSocket
    print(f"\n4. 连接WebSocket...")
    print(f"   user_id: {user_id}")
    print(f"   token: {token[:50]}...")
    
    try:
        success = await ws_client.connect(user_id, token)
        if success:
            print("✓ WebSocket连接成功！")
            
            # 6. 发送心跳
            print("\n5. 发送心跳...")
            await ws_client.send_message({"type": "ping"})
            
            # 等待响应
            await asyncio.sleep(2)
            
            # 7. 断开连接
            print("\n6. 断开连接...")
            await ws_client.disconnect()
            print("✓ 测试完成")
        else:
            print("✗ WebSocket连接失败")
    except Exception as e:
        print(f"✗ 连接过程出错: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(test_client_websocket())
