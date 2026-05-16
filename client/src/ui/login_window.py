"""
登录窗口 - PyQt6
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QCheckBox, QFrame, QRadioButton, QButtonGroup
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import asyncio
import sys
import json
import base64
import os
import platform
import hashlib
from pathlib import Path
from typing import Optional

try:
    from cryptography.fernet import Fernet
    FERNET_AVAILABLE = True
except ImportError:
    FERNET_AVAILABLE = False

from api.http_client import APIClient
from utils.paths import get_data_dir


class LoginWindow(QWidget):
    """登录窗口类"""
    
    # 信号定义
    login_success = pyqtSignal(dict)  # 传递用户信息
    _show_message = pyqtSignal(str, str, str)  # 类型, 标题, 消息
    _update_button = pyqtSignal(bool, str)  # 启用状态, 文本
    _show_unread_messages = pyqtSignal(list)  # 显示未读消息对话框
    
    def __init__(self, api_client: APIClient, parent=None):
        """
        初始化登录窗口

        Args:
            api_client: API客户端
            parent: 父窗口
        """
        super().__init__(parent)
        self.api_client = api_client
        self.is_register_mode = False
        self.login_by_phone = False  # 是否使用手机号登录
        self.remember_checkbox = None  # 记住密码复选框

        # 连接内部信号
        self._show_message.connect(self._handle_show_message)
        self._update_button.connect(self._handle_update_button)
        self._show_unread_messages.connect(self._handle_show_unread_messages)

        self.init_ui()

        # 加载保存的账号信息
        self._load_credentials()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("作业陪伴系统 - 登录")
        self.setFixedSize(400, 500)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        # 标题
        title_label = QLabel("作业陪伴系统")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel("登录您的账户")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("color: #666; font-size: 14px;")
        main_layout.addWidget(subtitle_label)
        
        main_layout.addSpacing(20)
        
        # 表单区域
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)
        
        # 登录方式选择（仅登录模式显示）
        self.login_method_layout = QHBoxLayout()
        login_method_label = QLabel("登录方式:")
        login_method_label.setStyleSheet("font-weight: bold;")
        
        self.login_method_group = QButtonGroup()
        self.username_radio = QRadioButton("用户名")
        self.phone_radio = QRadioButton("手机号")
        self.username_radio.setChecked(True)
        
        self.login_method_group.addButton(self.username_radio)
        self.login_method_group.addButton(self.phone_radio)
        
        self.username_radio.toggled.connect(self.on_login_method_changed)
        
        self.login_method_layout.addWidget(login_method_label)
        self.login_method_layout.addWidget(self.username_radio)
        self.login_method_layout.addWidget(self.phone_radio)
        self.login_method_layout.addStretch()
        
        form_layout.addLayout(self.login_method_layout)
        
        # 用户名输入
        self.username_layout = QVBoxLayout()
        self.username_layout.setSpacing(5)
        self.username_label = QLabel("用户名:")
        self.username_label.setStyleSheet("font-weight: bold;")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setMinimumHeight(35)
        self.username_layout.addWidget(self.username_label)
        self.username_layout.addWidget(self.username_input)
        form_layout.addLayout(self.username_layout)
        
        # 手机号输入（登录时切换显示，注册时可选）
        self.phone_layout = QVBoxLayout()
        self.phone_layout.setSpacing(5)
        self.phone_label = QLabel("手机号:")
        self.phone_label.setStyleSheet("font-weight: bold;")
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("请输入手机号")
        self.phone_input.setMinimumHeight(35)
        # 初始隐藏手机号输入
        self.phone_label.setVisible(False)
        self.phone_input.setVisible(False)
        self.phone_layout.addWidget(self.phone_label)
        self.phone_layout.addWidget(self.phone_input)
        form_layout.addLayout(self.phone_layout)
        
        # 密码
        password_layout = QVBoxLayout()
        password_layout.setSpacing(5)
        password_label = QLabel("密码:")
        password_label.setStyleSheet("font-weight: bold;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(35)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)
        
        # 记住密码
        self.remember_checkbox = QCheckBox("记住密码")
        form_layout.addWidget(self.remember_checkbox)
        
        main_layout.addLayout(form_layout)
        
        # 按钮区域
        button_layout = QVBoxLayout()
        button_layout.setSpacing(10)
        
        # 登录/注册按钮
        self.action_button = QPushButton("登录")
        self.action_button.setMinimumHeight(40)
        self.action_button.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
        """)
        self.action_button.clicked.connect(self.handle_action)
        button_layout.addWidget(self.action_button)
        
        # 切换登录/注册模式按钮
        self.toggle_button = QPushButton("还没有账号？立即注册")
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #007bff;
                border: none;
                text-decoration: underline;
            }
            QPushButton:hover {
                color: #0056b3;
            }
        """)
        self.toggle_button.clicked.connect(self.toggle_mode)
        button_layout.addWidget(self.toggle_button)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
    
    def on_login_method_changed(self, checked):
        """登录方式切换"""
        if not self.is_register_mode:  # 仅在登录模式下生效
            self.login_by_phone = self.phone_radio.isChecked()
            
            if self.login_by_phone:
                # 切换到手机号登录
                self.username_label.setVisible(False)
                self.username_input.setVisible(False)
                self.phone_label.setText("手机号:")
                self.phone_label.setVisible(True)
                self.phone_input.setVisible(True)
                self.phone_input.setPlaceholderText("请输入手机号")
            else:
                # 切换到用户名登录
                self.username_label.setVisible(True)
                self.username_input.setVisible(True)
                self.phone_label.setVisible(False)
                self.phone_input.setVisible(False)
    
    def toggle_mode(self):
        """切换登录/注册模式"""
        self.is_register_mode = not self.is_register_mode
        
        if self.is_register_mode:
            self.setWindowTitle("作业陪伴系统 - 注册")
            self.action_button.setText("注册")
            self.toggle_button.setText("已有账号？立即登录")
            
            # 注册模式：隐藏登录方式选择，显示用户名和手机号（可选）
            self.login_method_layout.setEnabled(False)
            for i in range(self.login_method_layout.count()):
                widget = self.login_method_layout.itemAt(i).widget()
                if widget:
                    widget.setVisible(False)
            
            self.username_label.setVisible(True)
            self.username_input.setVisible(True)
            self.phone_label.setText("手机号 (可选):")
            self.phone_label.setVisible(True)
            self.phone_input.setVisible(True)
            self.phone_input.setPlaceholderText("请输入手机号（可选）")
        else:
            self.setWindowTitle("作业陪伴系统 - 登录")
            self.action_button.setText("登录")
            self.toggle_button.setText("还没有账号？立即注册")
            
            # 登录模式：显示登录方式选择
            self.login_method_layout.setEnabled(True)
            for i in range(self.login_method_layout.count()):
                widget = self.login_method_layout.itemAt(i).widget()
                if widget:
                    widget.setVisible(True)
            
            # 根据当前选择显示对应输入框
            self.on_login_method_changed(True)
    
    def handle_action(self):
        """处理登录/注册操作"""
        password = self.password_input.text().strip()
        
        if not password:
            QMessageBox.warning(self, "警告", "请输入密码")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "警告", "密码长度至少6位")
            return
        
        if self.is_register_mode:
            # 注册模式：需要用户名
            username = self.username_input.text().strip()
            if not username:
                QMessageBox.warning(self, "警告", "请输入用户名")
                return
            
            phone = self.phone_input.text().strip() or None
            
            # 禁用按钮，防止重复点击
            self.action_button.setEnabled(False)
            self.action_button.setText("处理中...")
            
            # 使用独立线程运行异步任务
            import threading
            
            def run_async_register():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(self.register(username, password, phone))
                finally:
                    loop.close()
            
            thread = threading.Thread(target=run_async_register, daemon=True)
            thread.start()
        else:
            # 登录模式：根据选择使用用户名或手机号
            if self.login_by_phone:
                phone = self.phone_input.text().strip()
                if not phone:
                    QMessageBox.warning(self, "警告", "请输入手机号")
                    return
                login_identifier = phone
            else:
                username = self.username_input.text().strip()
                if not username:
                    QMessageBox.warning(self, "警告", "请输入用户名")
                    return
                login_identifier = username
            
            # 禁用按钮，防止重复点击
            self.action_button.setEnabled(False)
            self.action_button.setText("处理中...")
            
            import threading
            
            def run_async_login():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(self.login(login_identifier, password))
                finally:
                    loop.close()
            
            thread = threading.Thread(target=run_async_login, daemon=True)
            thread.start()
    
    async def register(self, username: str, password: str, phone: Optional[str]):
        """注册用户"""
        try:
            result = await self.api_client.register(
                username=username,
                password=password,
                phone=phone
            )
            # 使用信号在主线程显示消息
            self._show_message.emit("info", "成功", "注册成功！请登录")
            # 切换回登录模式（在主线程执行）
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(100, self.toggle_mode)
        except Exception as e:
            error_msg = str(e)
            if "username" in error_msg.lower() or "用户名" in error_msg:
                self._show_message.emit("warning", "注册失败", "用户名已存在")
            elif "phone" in error_msg.lower() or "手机号" in error_msg:
                self._show_message.emit("warning", "注册失败", "手机号已被注册")
            else:
                self._show_message.emit("warning", "注册失败", f"注册失败：{error_msg}")
        finally:
            # 使用信号更新按钮状态
            button_text = "登录" if not self.is_register_mode else "注册"
            self._update_button.emit(True, button_text)

    def _get_credentials_file(self) -> Path:
        """获取凭据文件路径"""
        return get_data_dir() / "credentials.json"

    def _get_fernet(self):
        """获取Fernet加密实例"""
        if not FERNET_AVAILABLE:
            return None
        machine_id = f"{platform.node()}-{os.getlogin()}"
        key = hashlib.sha256(machine_id.encode()).digest()
        key_b64 = base64.urlsafe_b64encode(key)
        return Fernet(key_b64)

    def _load_credentials(self):
        """加载保存的账号信息并填充到输入框"""
        try:
            cred_file = self._get_credentials_file()
            if cred_file.exists():
                with open(cred_file, "r", encoding="utf-8") as f:
                    creds = json.load(f)

                # 填充用户名
                username = creds.get("username", "")
                if username:
                    self.username_input.setText(username)

                # 解密密码（如果使用加密存储）
                password = ""
                encrypted_password = creds.get("encrypted_password")
                if encrypted_password and FERNET_AVAILABLE:
                    fernet = self._get_fernet()
                    if fernet:
                        try:
                            decrypted = fernet.decrypt(base64.b64decode(encrypted_password))
                            password = decrypted.decode()
                        except Exception:
                            pass

                if password:
                    self.password_input.setText(password)

                # 恢复登录方式
                login_by_phone = creds.get("login_by_phone", False)
                if login_by_phone:
                    self.phone_radio.setChecked(True)
                    self.on_login_method_changed(True)
                    phone = creds.get("phone", "")
                    if phone:
                        self.phone_input.setText(phone)
                else:
                    self.username_radio.setChecked(True)
                    self.on_login_method_changed(True)

                if self.remember_checkbox:
                    self.remember_checkbox.setChecked(True)

                print(f"[凭据加载] 已加载保存的账号: {username}")
            else:
                self.username_input.setText("shy")
                self.username_radio.setChecked(True)
                self.on_login_method_changed(True)
                print("[凭据加载] 无保存的凭据，已设置默认用户名 shy")
        except Exception as e:
            print(f"[凭据加载] 加载凭据失败: {e}")
            self.username_input.setText("shy")
            self.username_radio.setChecked(True)
            self.on_login_method_changed(True)

    def _save_credentials(self):
        """保存账号信息到本地文件（加密存储密码）"""
        try:
            username = self.username_input.text().strip()
            password = self.password_input.text().strip()
            login_by_phone = self.login_by_phone
            phone = self.phone_input.text().strip() if login_by_phone else ""

            # 加密密码存储
            creds = {
                "username": username,
                "login_by_phone": login_by_phone,
                "phone": phone
            }

            if FERNET_AVAILABLE:
                fernet = self._get_fernet()
                if fernet and password:
                    encrypted = fernet.encrypt(password.encode())
                    creds["encrypted_password"] = base64.b64encode(encrypted).decode()
                    creds["version"] = 2
            else:
                # 降级到明文存储
                creds["password"] = password
                creds["version"] = 1

            cred_file = self._get_credentials_file()
            with open(cred_file, "w", encoding="utf-8") as f:
                json.dump(creds, f, ensure_ascii=False, indent=2)

            print(f"[凭据保存] 已保存账号信息到 {cred_file}")
        except Exception as e:
            print(f"[凭据保存] 保存凭据失败: {e}")

    def _clear_credentials(self):
        """清除保存的账号信息"""
        try:
            cred_file = self._get_credentials_file()
            if cred_file.exists():
                cred_file.unlink()
                print(f"[凭据清除] ✓ 已清除保存的账号信息")
        except Exception as e:
            print(f"[凭据清除] 清除凭据失败: {e}")

    async def login(self, username: str, password: str):
        """登录"""
        try:
            # 登录并获取token和用户信息
            response = await self.api_client.login(username, password)
            
            # 从登录响应中提取用户信息
            user_info = response.get("user")
            
            if not user_info:
                # 如果登录响应没有用户信息，则单独获取
                user_info = await self.api_client.get_current_user()
            
            # 检查未读消息
            await self._check_unread_messages()

            # 保存账号信息（如果记住密码被勾选）
            if self.remember_checkbox and self.remember_checkbox.isChecked():
                self._save_credentials()
            else:
                self._clear_credentials()

            # 使用信号在主线程显示消息和发射登录成功信号
            self._show_message.emit("info", "成功", f"登录成功！欢迎，{user_info.get('nickname', username)}")
            self.login_success.emit(user_info)  # 发射登录成功信号
            # 不在这里关闭窗口，由main.py控制关闭时机
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "密码" in error_msg or "用户名" in error_msg:
                self._show_message.emit("warning", "登录失败", "用户名或密码错误")
            elif "403" in error_msg or "禁用" in error_msg:
                self._show_message.emit("warning", "登录失败", "账号已被禁用")
            else:
                self._show_message.emit("warning", "登录失败", f"登录失败：{error_msg}")
        finally:
            # 使用信号更新按钮状态
            self._update_button.emit(True, "登录")
    
    async def _check_unread_messages(self):
        """
        登录成功后检查未读消息
        
        Flow:
        1. 调用 GET /api/v1/messages/unread
        2. 如果有未读消息，通过信号显示对话框
        3. 用户关闭对话框后，调用 POST /api/v1/messages/mark-read
        4. 继续正常的登录流程
        """
        try:
            print("[未读消息检查] 开始检查未读消息...")
            
            # 调用API获取未读消息
            response = await self.api_client.get("/api/v1/messages/unread")
            
            # API直接返回消息列表
            messages = response if isinstance(response, list) else []
            
            print(f"[未读消息检查] 获取到 {len(messages)} 条未读消息")
            
            if messages:
                # 通过信号在主线程显示对话框
                print("[未读消息检查] 发送显示未读消息信号")
                self._show_unread_messages.emit(messages)
                
                # 标记消息为已读
                message_ids = [msg['id'] for msg in messages]
                print(f"[未读消息检查] 标记 {len(message_ids)} 条消息为已读")
                
                await self.api_client.post("/api/v1/messages/mark-read", 
                                          json={"message_ids": message_ids})
                
                print("[未读消息检查] ✓ 消息已标记为已读")
            else:
                print("[未读消息检查] 没有未读消息")
                
        except Exception as e:
            # 不阻塞登录流程，只记录错误
            print(f"[未读消息检查] ✗ 检查未读消息失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _handle_show_unread_messages(self, messages: list):
        """
        处理显示未读消息对话框（在主线程中执行）
        
        Args:
            messages: 未读消息列表
        
        UI:
        - 标题：您有 X 条未读消息
        - 内容：逐条显示消息内容和时间
        - 按钮：确定（关闭并标记为已读）
        """
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton
        from datetime import datetime
        
        print(f"[未读消息对话框] 在主线程中显示 {len(messages)} 条未读消息")
        
        # 保存消息到本地数据库
        try:
            from data.local_db import DatabaseManager
            db = DatabaseManager()
            
            for msg in messages:
                # 转换消息格式以匹配save_message的参数
                message_data = {
                    'message_id': msg.get('id'),
                    'from_user_id': msg.get('from_user_id'),
                    'from_nickname': msg.get('from_nickname', '家长'),
                    'content': msg.get('content', ''),
                    'message_type': msg.get('message_type', 'parent_reminder'),
                    'timestamp': msg.get('created_at', datetime.now().isoformat())
                }
                
                result = db.save_message(message_data)
                if result > 0:
                    print(f"[未读消息对话框] ✓ 消息 {msg.get('id')} 已保存到本地数据库")
                else:
                    print(f"[未读消息对话框] - 消息 {msg.get('id')} 已存在，跳过保存")
            
            db.close()
            print(f"[未读消息对话框] ✓ 所有消息已保存到本地数据库")
        except Exception as e:
            print(f"[未读消息对话框] ✗ 保存消息到本地数据库失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 创建对话框
        dialog = QDialog(self)
        dialog.setWindowTitle(f"您有 {len(messages)} 条未读消息")
        dialog.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        
        # 消息内容区域
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        
        # 构建消息内容
        content_parts = []
        for i, msg in enumerate(messages, 1):
            from_nickname = msg.get('from_nickname', '未知')
            content = msg.get('content', '')
            created_at = msg.get('created_at', '')
            
            # 格式化时间
            try:
                from utils.time_utils import format_full_datetime
                
                if created_at:
                    time_str = format_full_datetime(created_at)
                else:
                    time_str = '未知时间'
            except:
                time_str = created_at
            
            content_parts.append(
                f"【消息 {i}】\n"
                f"发送者: {from_nickname}\n"
                f"时间: {time_str}\n"
                f"内容: {content}\n"
                f"{'-' * 50}"
            )
        
        text_edit.setPlainText('\n\n'.join(content_parts))
        layout.addWidget(text_edit)
        
        # 确定按钮
        ok_button = QPushButton("确定")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        ok_button.clicked.connect(dialog.accept)
        layout.addWidget(ok_button)
        
        dialog.setLayout(layout)
        
        # 显示对话框（模态）
        dialog.exec()
        
        print("[未读消息对话框] ✓ 对话框已关闭")
    
    def _handle_show_message(self, msg_type: str, title: str, message: str):
        """在主线程中显示消息框"""
        if msg_type == "info":
            QMessageBox.information(self, title, message)
        elif msg_type == "warning":
            QMessageBox.warning(self, title, message)
        elif msg_type == "error":
            QMessageBox.critical(self, title, message)
    
    def _handle_update_button(self, enabled: bool, text: str):
        """在主线程中更新按钮状态"""
        self.action_button.setEnabled(enabled)
        self.action_button.setText(text)
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 可以在这里添加清理逻辑
        event.accept()

