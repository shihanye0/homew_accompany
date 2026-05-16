"""
消息显示面板 - 显示家长发送的消息
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont
from datetime import datetime
from typing import List, Dict, Optional
import asyncio


class MessageCard(QFrame):
    """单条消息卡片"""
    
    mark_read = pyqtSignal(int)  # 消息ID
    
    def __init__(self, message: Dict, parent=None):
        super().__init__(parent)
        self.message = message
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        # 根据已读状态设置不同的背景色
        is_read = self.message.get('is_read', False)
        bg_color = "#f8f9fa" if is_read else "#fff3cd"  # 未读消息用黄色背景
        
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        self.setStyleSheet(f"""
            MessageCard {{
                background-color: {bg_color};
                border-radius: 8px;
                padding: 10px;
                margin: 5px;
            }}
            MessageCard:hover {{
                background-color: #e9ecef;
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # 头部：发送者和时间
        header_layout = QHBoxLayout()
        
        # 发送者
        sender_label = QLabel(f"👤 {self.message.get('from_nickname', '未知')}")
        sender_font = QFont()
        sender_font.setBold(True)
        sender_label.setFont(sender_font)
        header_layout.addWidget(sender_label)
        
        header_layout.addStretch()
        
        # 已读/未读标签
        if is_read:
            status_label = QLabel("✓ 已读")
            status_label.setStyleSheet("color: #28a745; font-size: 12px;")
        else:
            status_label = QLabel("● 未读")
            status_label.setStyleSheet("color: #ffc107; font-size: 12px; font-weight: bold;")
        header_layout.addWidget(status_label)
        
        # 时间
        from utils.time_utils import format_message_time
        
        timestamp = self.message.get('timestamp', self.message.get('received_at', ''))
        if timestamp:
            time_str = format_message_time(timestamp)
        else:
            time_str = '未知时间'
        
        time_label = QLabel(time_str)
        time_label.setStyleSheet("color: #6c757d; font-size: 12px;")
        header_layout.addWidget(time_label)
        
        layout.addLayout(header_layout)
        
        # 消息内容
        content_label = QLabel(self.message.get('content', ''))
        content_label.setWordWrap(True)
        content_label.setStyleSheet("font-size: 14px; color: #212529;")
        layout.addWidget(content_label)
        
        self.setLayout(layout)


class MessagePanel(QWidget):
    """消息显示面板"""
    
    # 定义信号（在UI线程中处理）
    new_message_signal = pyqtSignal(dict)
    refresh_complete_signal = pyqtSignal()
    
    def __init__(self, local_db, http_client=None, parent=None):
        super().__init__(parent)
        self.local_db = local_db
        self.http_client = http_client  # HTTP客户端用于调用API
        self.messages: List[Dict] = []
        self.init_ui()
        self.load_recent_messages()
        
        # 连接信号到槽函数
        self.new_message_signal.connect(self._handle_new_message)
        self.refresh_complete_signal.connect(self._on_refresh_complete)
        
        # 自动刷新定时器（每30秒）
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.load_recent_messages)
        self.refresh_timer.start(30000)  # 30秒
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 标题栏
        title_layout = QHBoxLayout()
        
        title_label = QLabel("💌 家长消息")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_layout.addWidget(title_label)
        
        # 未读消息数量标签
        self.unread_label = QLabel("未读: 0")
        self.unread_label.setStyleSheet("""
            QLabel {
                background-color: #ffc107;
                color: white;
                border-radius: 10px;
                padding: 2px 10px;
                font-weight: bold;
            }
        """)
        title_layout.addWidget(self.unread_label)
        
        title_layout.addStretch()
        
        # 全部标记已读按钮
        mark_all_btn = QPushButton("✓ 全部已读")
        mark_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        mark_all_btn.clicked.connect(self.mark_all_read)
        title_layout.addWidget(mark_all_btn)
        
        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        refresh_btn.clicked.connect(self.load_recent_messages)
        title_layout.addWidget(refresh_btn)
        
        layout.addLayout(title_layout)
        
        # 消息列表（滚动区域）
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: white;
            }
        """)
        
        # 消息容器
        self.message_container = QWidget()
        self.message_layout = QVBoxLayout()
        self.message_layout.setSpacing(5)
        self.message_layout.addStretch()
        self.message_container.setLayout(self.message_layout)
        
        scroll_area.setWidget(self.message_container)
        layout.addWidget(scroll_area)
        
        self.setLayout(layout)
    
    def load_recent_messages(self):
        """加载最近的消息"""
        try:
            # 从本地数据库加载最近20条消息
            self.messages = self.local_db.get_recent_messages(limit=20)
            self.refresh_display()
            self.update_unread_count()
            
            # 智能标记已读：自动标记所有未读消息为已读
            self._auto_mark_read()
            
        except Exception as e:
            print(f"加载消息失败: {e}")
    
    def _auto_mark_read(self):
        """智能标记已读：看到即已读"""
        try:
            # 获取所有未读消息的ID
            unread_ids = [
                msg.get('message_id') 
                for msg in self.messages 
                if not msg.get('is_read', False) and msg.get('message_id')
            ]
            
            if not unread_ids:
                return
            
            # 标记本地数据库为已读
            for msg_id in unread_ids:
                self.local_db.mark_message_read(msg_id)
            
            # 调用服务器API标记已读（使用线程而不是asyncio.create_task）
            if self.http_client:
                self._mark_read_on_server_sync(unread_ids)
            
            # 更新消息列表中的状态
            for msg in self.messages:
                if msg.get('message_id') in unread_ids:
                    msg['is_read'] = True
            
            print(f"[智能已读] 自动标记了 {len(unread_ids)} 条消息为已读")
            
        except Exception as e:
            print(f"智能标记已读失败: {e}")
    
    async def _mark_read_on_server(self, message_ids: List[int]):
        """在服务器上标记消息为已读（已废弃，使用 _mark_read_on_server_sync）"""
        pass  # 已废弃
    
    def _mark_read_on_server_sync(self, message_ids: List[int]):
        """在服务器上标记消息为已读（使用线程）"""
        import threading
        import asyncio
        
        def mark_async():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(
                    self.http_client.post(
                        "/api/v1/messages/mark-read",
                        json={"message_ids": message_ids}
                    )
                )
                print(f"[服务器同步] 成功标记 {len(message_ids)} 条消息为已读")
            except Exception as e:
                print(f"服务器标记已读失败: {e}")
            finally:
                loop.close()
        
        thread = threading.Thread(target=mark_async, daemon=True)
        thread.start()
    
    def mark_all_read(self):
        """标记所有消息为已读"""
        try:
            # 获取所有未读消息的ID
            unread_ids = [
                msg.get('message_id') 
                for msg in self.messages 
                if not msg.get('is_read', False) and msg.get('message_id')
            ]
            
            if not unread_ids:
                QMessageBox.information(self, "提示", "没有未读消息")
                return
            
            # 标记本地数据库为已读
            for msg_id in unread_ids:
                self.local_db.mark_message_read(msg_id)
            
            # 调用服务器API标记已读（使用线程）
            if self.http_client:
                self._mark_read_on_server_sync(unread_ids)
            
            # 更新消息列表中的状态
            for msg in self.messages:
                if msg.get('message_id') in unread_ids:
                    msg['is_read'] = True
            
            # 刷新显示
            self.refresh_display()
            self.update_unread_count()
            
            QMessageBox.information(self, "成功", f"已标记 {len(unread_ids)} 条消息为已读")
            
        except Exception as e:
            print(f"标记全部已读失败: {e}")
            QMessageBox.warning(self, "错误", f"标记失败: {e}")
    
    def update_unread_count(self):
        """更新未读消息数量显示"""
        unread_count = sum(1 for msg in self.messages if not msg.get('is_read', False))
        self.unread_label.setText(f"未读: {unread_count}")
        
        if unread_count == 0:
            self.unread_label.setStyleSheet("""
                QLabel {
                    background-color: #28a745;
                    color: white;
                    border-radius: 10px;
                    padding: 2px 10px;
                    font-weight: bold;
                }
            """)
        else:
            self.unread_label.setStyleSheet("""
                QLabel {
                    background-color: #ffc107;
                    color: white;
                    border-radius: 10px;
                    padding: 2px 10px;
                    font-weight: bold;
                }
            """)
    
    def refresh_display(self):
        """刷新消息显示"""
        # 清空现有消息卡片
        while self.message_layout.count() > 1:  # 保留stretch
            item = self.message_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 添加消息卡片
        if not self.messages:
            # 显示空状态
            empty_label = QLabel("暂无消息")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet("color: #6c757d; font-size: 14px; padding: 20px;")
            self.message_layout.insertWidget(0, empty_label)
        else:
            # 按时间倒序显示（最新的在上面）
            for message in self.messages:
                card = MessageCard(message)
                self.message_layout.insertWidget(0, card)
    
    def add_message(self, message: Dict):
        """添加新消息（线程安全）"""
        # 通过信号在UI线程中处理
        self.new_message_signal.emit(message)
    
    def _handle_new_message(self, message: Dict):
        """处理新消息（在UI线程中执行）"""
        # 添加到列表开头
        self.messages.insert(0, message)
        
        # 限制消息数量
        if len(self.messages) > 20:
            self.messages = self.messages[:20]
        
        # 刷新显示
        self.refresh_display()
        self.update_unread_count()
        
        # 显示通知
        self.show_notification(message)
        
        # 保存到本地数据库
        try:
            self.local_db.save_message(message)
        except Exception as e:
            print(f"保存消息失败: {e}")
        
        # 智能标记已读：新消息显示后自动标记为已读
        if message.get('message_id'):
            try:
                self.local_db.mark_message_read(message['message_id'])
                message['is_read'] = True

                # 同步到服务器（使用线程而不是asyncio.create_task，避免Qt事件循环问题）
                if self.http_client:
                    self._mark_read_on_server_sync([message['message_id']])

                # 刷新显示和未读数量
                self.refresh_display()
                self.update_unread_count()

            except Exception as e:
                print(f"智能标记新消息已读失败: {e}")
    
    def _on_refresh_complete(self):
        """刷新完成回调"""
        self.update_unread_count()
    
    def show_notification(self, message: Dict):
        """显示消息通知（在UI线程中执行）"""
        from_nickname = message.get('from_nickname', '未知')
        content = message.get('content', '')
        
        # 创建通知对话框
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("新消息")
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setText(f"来自 {from_nickname} 的消息")
        msg_box.setInformativeText(content)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QLabel {
                font-size: 14px;
            }
        """)
        
        # 非阻塞显示
        msg_box.show()
    
    def get_unread_count(self) -> int:
        """获取未读消息数量"""
        return sum(1 for msg in self.messages if not msg.get('is_read', False))
    
    def cleanup(self):
        """清理资源"""
        if hasattr(self, 'refresh_timer'):
            self.refresh_timer.stop()
