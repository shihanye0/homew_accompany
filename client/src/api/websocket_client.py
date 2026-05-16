"""
WebSocket客户端模块
"""

import asyncio
import json
import time
from typing import Optional, Callable, Dict, Any
from enum import Enum
import websockets
from websockets.client import WebSocketClientProtocol
from PyQt6.QtCore import QObject, pyqtSignal


class ConnectionState(Enum):
    """连接状态枚举"""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    RECONNECTING = "reconnecting"
    FAILED = "failed"


class WebSocketClient(QObject):
    """WebSocket客户端类"""
    
    # PyQt信号
    state_changed = pyqtSignal(str)  # 连接状态变更
    message_received = pyqtSignal(dict)  # 接收到消息
    error_occurred = pyqtSignal(str)  # 发生错误
    
    def __init__(self, base_url: str = "ws://localhost:8000"):
        """
        初始化WebSocket客户端
        
        Args:
            base_url: WebSocket服务器基础URL
        """
        super().__init__()
        
        self.base_url = base_url
        self.websocket: Optional[WebSocketClientProtocol] = None
        self.state = ConnectionState.DISCONNECTED
        
        # 连接参数
        self.user_id: Optional[int] = None
        self.token: Optional[str] = None
        
        # 心跳配置
        self.heartbeat_interval = 30  # 秒
        self.heartbeat_timeout = 10  # 秒
        self.last_pong_time = 0
        
        # 重连配置
        self.max_retries = 10
        self.retry_count = 0
        self.base_delay = 1  # 秒
        
        # 异步任务
        self.heartbeat_task: Optional[asyncio.Task] = None
        self.receive_task: Optional[asyncio.Task] = None
        self.reconnect_task: Optional[asyncio.Task] = None
        
        # 事件循环
        self.loop: Optional[asyncio.AbstractEventLoop] = None
    
    async def connect(self, user_id: int, token: str) -> bool:
        """
        连接到WebSocket服务器

        Args:
            user_id: 用户ID
            token: JWT Token

        Returns:
            是否连接成功
        """
        self.user_id = user_id
        self.token = token

        # 保存当前事件循环
        self.loop = asyncio.get_event_loop()

        try:
            self._set_state(ConnectionState.CONNECTING)

            # 【安全修复】通过HTTP header传递token（使用subprotocol）
            # 构建WebSocket URL（不再包含token）
            ws_url = f"{self.base_url}/api/v1/ws/status/{user_id}"

            # 通过extra_headers传递token到Authorization header
            extra_headers = {
                "Authorization": f"Bearer {token}"
            }

            print(f"连接WebSocket: {ws_url}")  # 不再打印token

            # 建立连接（传递Authorization header）
            self.websocket = await websockets.connect(
                ws_url,
                ping_interval=None,  # 禁用自动ping，使用自定义心跳
                close_timeout=10,
                extra_headers=extra_headers
            )

            self._set_state(ConnectionState.CONNECTED)
            self.retry_count = 0
            self.last_pong_time = time.time()

            # 启动心跳和接收任务
            self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())
            self.receive_task = asyncio.create_task(self._receive_loop())

            print(f"✓ WebSocket连接成功: {ws_url}")
            return True

        except Exception as e:
            self._set_state(ConnectionState.DISCONNECTED)
            error_msg = f"WebSocket连接失败: {str(e)}"
            print(f"✗ {error_msg}")
            self.error_occurred.emit(error_msg)
            return False
    
    async def disconnect(self):
        """断开WebSocket连接"""
        try:
            # 取消异步任务
            if self.heartbeat_task:
                self.heartbeat_task.cancel()
                self.heartbeat_task = None
            
            if self.receive_task:
                self.receive_task.cancel()
                self.receive_task = None
            
            if self.reconnect_task:
                self.reconnect_task.cancel()
                self.reconnect_task = None
            
            # 关闭WebSocket连接
            if self.websocket:
                await self.websocket.close()
                self.websocket = None
            
            self._set_state(ConnectionState.DISCONNECTED)
            print("✓ WebSocket连接已关闭")
            
        except Exception as e:
            print(f"✗ 关闭WebSocket连接时出错: {e}")
    
    async def send_message(self, message: Dict[str, Any]) -> bool:
        """
        发送消息
        
        Args:
            message: 消息字典
            
        Returns:
            是否发送成功
        """
        if not self.is_connected():
            print("✗ WebSocket未连接，无法发送消息")
            return False
        
        try:
            # 添加时间戳
            if 'timestamp' not in message:
                from datetime import datetime
                message['timestamp'] = datetime.now().isoformat()
            
            # 发送JSON消息
            await self.websocket.send(json.dumps(message))
            return True
            
        except Exception as e:
            print(f"✗ 发送消息失败: {e}")
            self.error_occurred.emit(f"发送消息失败: {str(e)}")
            return False
    
    async def send_status_update(self, data: Dict[str, Any]) -> bool:
        """
        发送状态更新消息
        
        Args:
            data: 状态数据
            
        Returns:
            是否发送成功
        """
        message = {
            "type": "status_update",
            "user_id": self.user_id,
            "data": data
        }
        return await self.send_message(message)
    
    def is_connected(self) -> bool:
        """
        检查是否已连接
        
        Returns:
            是否已连接
        """
        return (
            self.state == ConnectionState.CONNECTED and
            self.websocket is not None and
            not self.websocket.closed
        )
    
    async def _heartbeat_loop(self):
        """心跳循环"""
        try:
            while self.is_connected():
                # 发送ping消息
                await self.send_message({"type": "ping"})
                ping_sent_time = time.time()

                # 等待心跳间隔
                await asyncio.sleep(self.heartbeat_interval)

                # 检查是否收到pong
                time_since_pong = time.time() - self.last_pong_time
                if time_since_pong > self.heartbeat_interval + self.heartbeat_timeout:
                    # 额外检查：确保至少等待了一个完整周期
                    time_since_ping = time.time() - ping_sent_time
                    if time_since_ping >= self.heartbeat_interval:
                        print(f"✗ 心跳超时 ({time_since_pong:.1f}秒未收到pong)，连接可能已断开")
                        await self._handle_disconnect()
                        break

        except asyncio.CancelledError:
            print("心跳任务已取消")
        except Exception as e:
            print(f"✗ 心跳循环出错: {e}")
            await self._handle_disconnect()
    
    async def _receive_loop(self):
        """接收消息循环"""
        try:
            while self.is_connected():
                # 接收消息
                message_str = await self.websocket.recv()
                
                # 解析JSON
                try:
                    message = json.loads(message_str)
                    await self._handle_message(message)
                except json.JSONDecodeError as e:
                    print(f"✗ 解析消息失败: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            print("✗ WebSocket连接已关闭")
            await self._handle_disconnect()
        except asyncio.CancelledError:
            print("接收任务已取消")
        except Exception as e:
            print(f"✗ 接收消息出错: {e}")
            await self._handle_disconnect()
    
    async def _handle_message(self, message: Dict[str, Any]):
        """
        处理接收到的消息
        
        Args:
            message: 消息字典
        """
        msg_type = message.get("type")
        
        if msg_type == "pong":
            # 更新最后pong时间
            self.last_pong_time = time.time()
            
        elif msg_type == "alert":
            # 推送提醒消息
            print(f"收到提醒: {message.get('message')}")
            self.message_received.emit(message)
            
        elif msg_type == "notification":
            # 推送通知消息
            print(f"收到通知: {message.get('message')}")
            self.message_received.emit(message)
            
        elif msg_type == "parent_message":
            # 来自家长的消息
            data = message.get("data", {})
            content = data.get("content", "")
            from_nickname = data.get("from_nickname", "家长")
            print(f"收到家长消息: {from_nickname} - {content}")
            self.message_received.emit(message)
            
        elif msg_type == "child_status_change":
            # 孩子状态变更（家长端接收）
            data = message.get("data", {})
            child_username = data.get("child_username", "")
            status = data.get("status", "")
            print(f"孩子状态变更: {child_username} -> {status}")
            self.message_received.emit(message)
            
        else:
            # 其他消息类型
            self.message_received.emit(message)
    
    async def _handle_disconnect(self):
        """处理断开连接"""
        if self.state == ConnectionState.RECONNECTING:
            return  # 已经在重连中
        
        self._set_state(ConnectionState.DISCONNECTED)
        
        # 启动重连
        if self.retry_count < self.max_retries:
            self.reconnect_task = asyncio.create_task(self._reconnect())
    
    async def _reconnect(self):
        """重连逻辑"""
        self._set_state(ConnectionState.RECONNECTING)

        while self.retry_count < self.max_retries:
            self.retry_count += 1

            # 计算延迟（指数退避，最大30秒）
            delay = min(self.base_delay * (2 ** (self.retry_count - 1)), 30)  # 从60改为30

            print(f"尝试重连 ({self.retry_count}/{self.max_retries})，等待 {delay} 秒...")
            await asyncio.sleep(delay)

            # 尝试重连
            success = await self.connect(self.user_id, self.token)
            if success:
                print("✓ 重连成功")
                return

        # 重连失败
        self._set_state(ConnectionState.FAILED)
        print(f"✗ 重连失败，已达到最大重试次数 ({self.max_retries})")
        self.error_occurred.emit("重连失败，请检查网络连接")
    
    def _set_state(self, state: ConnectionState):
        """
        设置连接状态
        
        Args:
            state: 新状态
        """
        if self.state != state:
            self.state = state
            self.state_changed.emit(state.value)
            print(f"WebSocket状态变更: {state.value}")
    
    def get_state(self) -> str:
        """
        获取当前连接状态
        
        Returns:
            状态字符串
        """
        return self.state.value
    
    def reset_retry_count(self):
        """重置重试计数"""
        self.retry_count = 0

