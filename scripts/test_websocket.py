"""
WebSocket功能测试脚本
"""

import asyncio
import json
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import websockets


async def test_websocket_connection():
    """测试WebSocket连接"""
    
    # 测试参数
    user_id = 1
    token = "your_jwt_token_here"  # 需要先登录获取token
    ws_url = f"ws://localhost:8000/api/v1/ws/status/{user_id}?token={token}"
    
    print(f"连接到: {ws_url}")
    
    try:
        async with websockets.connect(ws_url) as websocket:
            print("✓ WebSocket连接成功")
            
            # 测试1: 发送ping消息
            print("\n测试1: 发送ping消息")
            ping_message = {
                "type": "ping"
            }
            await websocket.send(json.dumps(ping_message))
            print(f"发送: {ping_message}")
            
            # 接收pong响应
            response = await websocket.recv()
            response_data = json.loads(response)
            print(f"接收: {response_data}")
            
            if response_data.get("type") == "pong":
                print("✓ 心跳测试通过")
            
            # 测试2: 发送状态更新
            print("\n测试2: 发送状态更新")
            status_message = {
                "type": "status_update",
                "data": {
                    "session_id": "test-session-123",
                    "focus_score": 85.5,
                    "posture_status": "normal",
                    "alert_events": [
                        {
                            "event_type": "head_down",
                            "severity": "medium",
                            "duration": 5,
                            "timestamp": "2024-12-30T10:00:00Z"
                        }
                    ],
                    "camera_status": "active"
                }
            }
            await websocket.send(json.dumps(status_message))
            print(f"发送: {json.dumps(status_message, indent=2, ensure_ascii=False)}")
            
            # 等待可能的推送消息
            print("\n等待服务器推送消息（5秒）...")
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                response_data = json.loads(response)
                print(f"接收推送: {json.dumps(response_data, indent=2, ensure_ascii=False)}")
            except asyncio.TimeoutError:
                print("未收到推送消息")
            
            print("\n✓ 所有测试完成")
    
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"✗ 连接失败: {e}")
        print("提示: 请确保已启动后端服务，并使用有效的JWT Token")
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


async def test_with_login():
    """先登录获取token，然后测试WebSocket"""
    import aiohttp
    
    # 登录获取token
    login_url = "http://localhost:8000/api/v1/auth/login"
    login_data = {
        "username": "test_user",
        "password": "test_password"
    }
    
    print("步骤1: 登录获取Token")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(login_url, json=login_data) as response:
                if response.status == 200:
                    result = await response.json()
                    token = result.get("access_token")
                    user_id = result.get("user_id")
                    print(f"✓ 登录成功: user_id={user_id}")
                    
                    # 测试WebSocket
                    print("\n步骤2: 测试WebSocket连接")
                    ws_url = f"ws://localhost:8000/api/v1/ws/status/{user_id}?token={token}"
                    
                    async with websockets.connect(ws_url) as websocket:
                        print("✓ WebSocket连接成功")
                        
                        # 发送ping
                        await websocket.send(json.dumps({"type": "ping"}))
                        response = await websocket.recv()
                        print(f"收到响应: {response}")
                        
                        print("\n✓ 完整测试通过")
                else:
                    print(f"✗ 登录失败: {response.status}")
                    text = await response.text()
                    print(text)
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("=" * 60)
    print("WebSocket功能测试")
    print("=" * 60)
    
    print("\n选择测试模式:")
    print("1. 使用已有Token测试（需要手动填写token）")
    print("2. 先登录再测试（需要已注册的用户）")
    
    choice = input("\n请选择 (1/2): ").strip()
    
    if choice == "1":
        print("\n提示: 请先在 test_websocket.py 中填写有效的JWT Token")
        asyncio.run(test_websocket_connection())
    elif choice == "2":
        asyncio.run(test_with_login())
    else:
        print("无效选择")
