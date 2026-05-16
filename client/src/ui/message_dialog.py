"""
消息对话框 - 显示来自父母的消息
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTextEdit, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime


class MessageDialog(QDialog):
    """消息对话框"""
    
    message_read = pyqtSignal(int)  # 消息已读信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.messages = []
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("来自父母的消息")
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("💌 父母的关心")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # 消息列表
        self.message_list = QListWidget()
        self.message_list.itemClicked.connect(self._on_message_clicked)
        layout.addWidget(self.message_list)
        
        # 消息详情
        self.message_detail = QTextEdit()
        self.message_detail.setReadOnly(True)
        self.message_detail.setMaximumHeight(150)
        self.message_detail.hide()
        layout.addWidget(self.message_detail)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.mark_read_button = QPushButton("标记已读")
        self.mark_read_button.clicked.connect(self._mark_as_read)
        self.mark_read_button.setEnabled(False)
        button_layout.addWidget(self.mark_read_button)
        
        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def set_messages(self, messages: list):
        """设置消息列表"""
        self.messages = messages
        self._refresh_list()
    
    def _refresh_list(self):
        """刷新消息列表"""
        self.message_list.clear()

        if not self.messages:
            item = QListWidgetItem("暂无消息")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.message_list.addItem(item)
            return

        for msg in self.messages:
            # 格式化时间（包含日期）
            from utils.time_utils import format_datetime

            try:
                # format_datetime 已经返回 "YYYY-MM-DD HH:MM" 格式
                time_str = format_datetime(msg['created_at'])
            except Exception as e:
                print(f"格式化时间失败: {e}")
                time_str = msg['created_at']

            # 创建列表项
            is_read = msg.get('is_read', False)
            prefix = "✓ " if is_read else "🔴 "
            item_text = f"{prefix}{time_str} - {msg['content'][:30]}..."

            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, msg)

            # 未读消息加粗
            if not is_read:
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            
            self.message_list.addItem(item)
    
    def _on_message_clicked(self, item: QListWidgetItem):
        """消息被点击"""
        msg = item.data(Qt.ItemDataRole.UserRole)
        if not msg:
            return
        
        # 显示详情
        self.message_detail.setPlainText(msg['content'])
        self.message_detail.show()
        
        # 启用标记已读按钮
        if not msg.get('is_read', False):
            self.mark_read_button.setEnabled(True)
        else:
            self.mark_read_button.setEnabled(False)
    
    def _mark_as_read(self):
        """标记为已读"""
        current_item = self.message_list.currentItem()
        if not current_item:
            return
        
        msg = current_item.data(Qt.ItemDataRole.UserRole)
        if not msg:
            return
        
        # 发送已读信号
        self.message_read.emit(msg['id'])
        
        # 更新UI
        msg['is_read'] = True
        self._refresh_list()
        self.mark_read_button.setEnabled(False)
