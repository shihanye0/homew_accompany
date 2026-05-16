"""
HTTP客户端 - 与后端API通信
"""

import aiohttp
import json
import base64
import os
from typing import Optional, Dict, Any
from pathlib import Path

try:
    from cryptography.fernet import Fernet
    FERNET_AVAILABLE = True
except ImportError:
    FERNET_AVAILABLE = False

from utils.paths import get_token_file

# 默认HTTP超时配置
DEFAULT_TIMEOUT = aiohttp.ClientTimeout(
    total=15,      # 总超时15秒
    connect=5,     # 连接超时5秒
    sock_read=10   # 读取超时10秒
)


class APIClient:
    """API客户端类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化API客户端
        
        Args:
            base_url: API基础URL
        """
        self.base_url = base_url
        self.token: Optional[str] = None
        self.token_file = get_token_file()
        self._load_token()
    
    def _get_fernet(self):
        """获取Fernet加密实例，使用机器唯一标识作为密钥"""
        if not FERNET_AVAILABLE:
            return None

        # 使用机器唯一标识生成密钥（用户名+主机名）
        import platform
        import hashlib

        machine_id = f"{platform.node()}-{os.getlogin()}"
        key = hashlib.sha256(machine_id.encode()).digest()
        key_b64 = base64.urlsafe_b64encode(key)

        return Fernet(key_b64)

    def _load_token(self):
        """从本地文件加载Token（支持加密存储）"""
        try:
            if self.token_file.exists():
                with open(self.token_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # 尝试解密（兼容旧版本明文存储）
                if 'access_token' in data:
                    self.token = data.get('access_token')
                elif 'encrypted_token' in data and FERNET_AVAILABLE:
                    fernet = self._get_fernet()
                    if fernet:
                        try:
                            encrypted = base64.b64decode(data['encrypted_token'])
                            decrypted = fernet.decrypt(encrypted)
                            self.token = decrypted.decode()
                        except Exception:
                            pass  # 解密失败，保留为空
        except Exception as e:
            print(f"加载Token失败: {e}")

    def _save_token(self, token: str):
        """保存Token到本地文件（加密存储）"""
        try:
            self.token_file.parent.mkdir(parents=True, exist_ok=True)

            # 优先使用加密存储
            if FERNET_AVAILABLE:
                fernet = self._get_fernet()
                if fernet:
                    encrypted = fernet.encrypt(token.encode())
                    data = {
                        'encrypted_token': base64.b64encode(encrypted).decode(),
                        'version': 2  # 加密版本
                    }
                else:
                    # Fernet不可用，降级到明文存储
                    data = {'access_token': token, 'version': 1}
            else:
                # 降级到明文存储（带警告）
                print("警告: cryptography库未安装，Token将使用明文存储")
                data = {'access_token': token, 'version': 1}

            with open(self.token_file, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            self.token = token
        except Exception as e:
            print(f"保存Token失败: {e}")
    
    def _clear_token(self):
        """清除Token"""
        try:
            if self.token_file.exists():
                self.token_file.unlink()
            self.token = None
        except Exception as e:
            print(f"清除Token失败: {e}")
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        发送HTTP请求（带重试机制）
        
        Args:
            method: HTTP方法
            endpoint: API端点
            data: 请求数据
            params: 查询参数
            max_retries: 最大重试次数（默认3次）
            
        Returns:
            Dict[str, Any]: 响应数据
        """
        import asyncio
        
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        
        last_exception = None
        
        for attempt in range(max_retries + 1):  # +1 因为第一次不算重试
            try:
                async with aiohttp.ClientSession(timeout=DEFAULT_TIMEOUT) as session:
                    async with session.request(
                        method,
                        url,
                        json=data,
                        params=params,
                        headers=headers
                    ) as response:
                        if response.status >= 400:
                            error_text = await response.text()
                            raise Exception(f"HTTP {response.status}: {error_text}")

                        return await response.json()
            
            except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as e:
                # 网络错误，可以重试
                last_exception = e
                if attempt < max_retries:
                    # 指数退避：2^attempt 秒
                    wait_time = 2 ** attempt
                    print(f"网络请求失败，{wait_time}秒后重试 (第{attempt + 1}次重试): {e}")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    print(f"网络请求重试{max_retries}次后仍然失败: {e}")
                    raise e
            
            except Exception as e:
                # 其他错误（如HTTP 4xx, 5xx），不重试
                print(f"请求失败，不重试: {e}")
                raise e
        
        # 如果所有重试都失败了
        if last_exception:
            raise last_exception
    
    async def register(
        self,
        username: str,
        password: str,
        phone: Optional[str] = None,
        nickname: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        用户注册
        
        Args:
            username: 用户名
            password: 密码
            phone: 手机号
            nickname: 昵称
            
        Returns:
            Dict[str, Any]: 用户信息
        """
        data = {
            "username": username,
            "password": password,
            "phone": phone,
            "nickname": nickname or username
        }
        return await self._request("POST", "/api/v1/auth/register", data=data)
    
    async def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        用户登录
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            Dict[str, Any]: Token信息
        """
        # OAuth2密码流使用表单数据
        url = f"{self.base_url}/api/v1/auth/login"
        data = aiohttp.FormData()
        data.add_field('username', username)
        data.add_field('password', password)
        
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10, connect=5)) as session:
            async with session.post(url, data=data) as response:
                if response.status >= 400:
                    error_text = await response.text()
                    raise Exception(f"HTTP {response.status}: {error_text}")
                
                result = await response.json()
                # 保存Token
                self._save_token(result['access_token'])
                return result
    
    async def logout(self):
        """用户登出"""
        self._clear_token()
    
    async def get_current_user(self) -> Dict[str, Any]:
        """
        获取当前用户信息
        
        Returns:
            Dict[str, Any]: 用户信息
        """
        return await self._request("GET", "/api/v1/auth/me")
    
    async def update_user(
        self,
        user_id: int,
        nickname: Optional[str] = None,
        phone: Optional[str] = None,
        password: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        更新用户信息
        
        Args:
            user_id: 用户ID
            nickname: 昵称
            phone: 手机号
            password: 新密码
            
        Returns:
            Dict[str, Any]: 更新后的用户信息
        """
        data = {}
        if nickname is not None:
            data['nickname'] = nickname
        if phone is not None:
            data['phone'] = phone
        if password is not None:
            data['password'] = password
        
        return await self._request("PUT", f"/api/v1/users/{user_id}", data=data)
    
    async def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        发送GET请求
        
        Args:
            endpoint: API端点
            params: 查询参数
            
        Returns:
            Dict[str, Any]: 响应数据
        """
        return await self._request("GET", endpoint, params=params)
    
    async def post(self, endpoint: str, json: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        发送POST请求
        
        Args:
            endpoint: API端点
            json: JSON数据
            
        Returns:
            Dict[str, Any]: 响应数据
        """
        return await self._request("POST", endpoint, data=json)
    
    def is_authenticated(self) -> bool:
        """检查是否已认证"""
        return self.token is not None
    
    def get_token(self) -> Optional[str]:
        """
        获取当前Token
        
        Returns:
            Optional[str]: Token字符串，如果未登录则返回None
        """
        return self.token
    
    async def is_network_available(self) -> bool:
        """
        检测网络是否可用

        尝试ping后端服务器或调用健康检查端点来判断网络连接状态。

        Returns:
            bool: True表示网络可用，False表示网络不可用
        """
        try:
            # 尝试调用一个轻量级的健康检查端点
            # 如果没有专门的健康检查端点，使用根路径
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(f"{self.base_url}/") as response:
                    # 只要能收到响应（不管状态码），就认为网络可用
                    return True
        except Exception as e:
            print(f"网络检测失败: {e}")
            return False

    async def upload_detection(
        self,
        session_id: str,
        detected_objects: list,
        phone_duration: int = 0,
        focus_score: float = 100.0
    ) -> Dict[str, Any]:
        """
        上传物体检测结果

        Args:
            session_id: 学习会话ID
            detected_objects: 检测到的物品列表
            phone_duration: 手机使用时长（秒）
            focus_score: 专注度评分 (0-100)

        Returns:
            Dict[str, Any]: 上传结果
        """
        data = {
            "session_id": session_id,
            "detected_objects": detected_objects,
            "phone_duration": phone_duration,
            "focus_score": focus_score
        }
        return await self._request("POST", "/api/v1/detection/upload", data=data)

    async def get_current_detection(self, child_id: int) -> Dict[str, Any]:
        """
        获取孩子当前的检测状态（家长端调用）

        Args:
            child_id: 孩子用户ID

        Returns:
            Dict[str, Any]: 当前检测状态
        """
        return await self._request("GET", f"/api/v1/detection/current/{child_id}")
