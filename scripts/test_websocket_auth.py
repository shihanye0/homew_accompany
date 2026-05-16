"""
测试WebSocket认证
"""

import asyncio
import websockets
import json
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'client', 'src'))

from api.http_client import APIClient


async def test_websocket():
    """测试WebSocket连接"""
    
    # 1. 登录获取Token
    print("1. 登录获取Token...")
    api_client = APIClient()
    
    try:
        token_data = await api_client.login("shy", "123456")
        token = token_data.get("access_token")
        print(f"✓ 登录成功，Token: {token[:50]}...")
        
        # 2. 获取用户信息
        user_info = await api_client.get_current_user()
        user_id = user_info.get("id")
        username = user_info.get("username")
        print(f"✓ 用户信息: ID={user_id}, username={username}")
        
        # 3. 连接WebSocket
        print(f"\n2. 连接WebSocket...")
        ws_url = f"ws://localhost:8000/api/v1/ws/status/{user_id}?token={token}"
        print(f"WebSocket URL: {ws_url}")
        
        async with websockets.connect(ws_url) as websocket:
            print("✓ WebSocket连接成功！")
            
            # 4. 发送心跳消息
            print("\n3. 发送心跳消息...")
            ping_msg = {"type": "ping"}
            await websocket.send(json.dumps(ping_msg))
            print(f"发送: {ping_msg}")
            
            # 5. 接收响应
            response = await websocket.recv()
            response_data = json.loads(response)
            print(f"接收: {response_data}")
            
            if response_data.get("type") == "pong":
                print("✓ 心跳测试成功！")
            
            # 6. 发送状态更新
            print("\n4. 发送状态更新...")
            status_msg = {
                "type": "status_update",
                "data": {
                    "session_id": "test-session-123",
                    "focus_score": 85.5,
                    "alert_events": [
                        {
                            "event_type": "head_down",
                            "severity": "medium",
                            "duration": 5,
                            "timestamp": "2026-01-03T10:00:00"
                        }
                    ]
                }
            }
            await websocket.send(json.dumps(status_msg))
            print(f"发送: {status_msg}")
            
            # 等待可能的响应
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                response_data = json.loads(response)
                print(f"接收: {response_data}")
            except asyncio.TimeoutError:
                print("(无响应，正常)")
            
            print("\n✓ WebSocket测试完成！")
    
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"✗ WebSocket连接失败: HTTP {e.status_code}")
        print(f"  原因: {e}")
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_websocket())
