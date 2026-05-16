"""
AI智能建议窗口
显示学习建议和跟踪采纳情况
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QMessageBox, QTabWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from datetime import datetime
from typing import List, Dict
from ..core.ai_advisor import AIAdvisor
from ..data.local_db import DatabaseManager
from ..utils.time_utils import parse_utc_time, format_beijing_time_short


class SuggestionCard(QFrame):
    """建议卡片组件"""
    
    def __init__(self, suggestion: Dict, on_adopt, parent=None):
        super().__init__(parent)
        self.suggestion = suggestion
        self.on_adopt = on_adopt
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI"""
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setLineWidth(2)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # 标题和优先级
        header_layout = QHBoxLayout()
        
        # 优先级标签
        priority_colors = {
            'high': '#F44336',
            'medium': '#FF9800',
            'low': '#4CAF50'
        }
        priority_texts = {
            'high': '高优先级',
            'medium': '中优先级',
            'low': '低优先级'
        }
        
        priority_label = QLabel(priority_texts.get(self.suggestion['priority'], ''))
        priority_label.setFont(QFont('Microsoft YaHei', 9, QFont.Weight.Bold))
        priority_label.setStyleSheet(f"""
            background-color: {priority_colors.get(self.suggestion['priority'], '#999')};
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
        """)
        header_layout.addWidget(priority_label)
        
        # 类别标签
        category_texts = {
            'focus': '专注度',
            'behavior': '行为习惯',
            'health': '健康提醒',
            'study': '学习计划'
        }
        category_label = QLabel(category_texts.get(self.suggestion['category'], ''))
        category_label.setFont(QFont('Microsoft YaHei', 9))
        category_label.setStyleSheet("""
            background-color: #E0E0E0;
            padding: 4px 8px;
            border-radius: 4px;
        """)
        header_layout.addWidget(category_label)
        
        header_layout.addStretch(1)
        layout.addLayout(header_layout)
        
        # 标题
        title_label = QLabel(self.suggestion['title'])
        title_label.setFont(QFont('Microsoft YaHei', 12, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # 描述
        desc_label = QLabel(self.suggestion['description'])
        desc_label.setFont(QFont('Microsoft YaHei', 10))
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        # 建议行动
        action_label = QLabel(f"建议行动: {self.suggestion['action']}")
        action_label.setFont(QFont('Microsoft YaHei', 9))
        action_label.setWordWrap(True)
        action_label.setStyleSheet("color: #1976D2; padding: 8px; background-color: #E3F2FD; border-radius: 4px;")
        layout.addWidget(action_label)
        
        # 采纳按钮
        adopt_btn = QPushButton("✓ 已采纳")
        adopt_btn.setFont(QFont('Microsoft YaHei', 9))
        adopt_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 6px 12px;
                border-radius: 4px;
                border: none;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        adopt_btn.clicked.connect(lambda: self.on_adopt(self.suggestion))
        layout.addWidget(adopt_btn)
        
        # 设置卡片样式
        self.setStyleSheet("""
            SuggestionCard {
                background-color: white;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px;
            }
        """)


class AIAdvisorWindow(QWidget):
    """AI智能建议窗口"""
    
    def __init__(self, db: DatabaseManager, user_id: int, parent=None):
        super().__init__(parent)
        self.db = db
        self.user_id = user_id
        self.advisor = AIAdvisor(db)
        
        self.setWindowTitle("AI智能建议")
        self.setMinimumSize(800, 600)
        
        self._init_ui()
        self._load_suggestions()
        
        # 定时刷新建议
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self._load_suggestions)
        self.refresh_timer.start(300000)  # 每5分钟刷新一次
        
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 标题栏
        header_layout = QHBoxLayout()
        
        title_label = QLabel("🤖 AI智能建议")
        title_label.setFont(QFont('Microsoft YaHei', 16, QFont.Weight.Bold))
        header_layout.addWidget(title_label)
        
        header_layout.addStretch(1)
        
        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setFont(QFont('Microsoft YaHei', 10))
        refresh_btn.clicked.connect(self._load_suggestions)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # 说明文字
        info_label = QLabel("基于您的学习数据，AI为您生成以下建议：")
        info_label.setFont(QFont('Microsoft YaHei', 10))
        info_label.setStyleSheet("color: #666;")
        layout.addWidget(info_label)
        
        # 标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont('Microsoft YaHei', 10))
        
        # 当前建议标签页
        self.current_tab = self._create_suggestions_tab()
        self.tab_widget.addTab(self.current_tab, "当前建议")
        
        # 历史记录标签页
        self.history_tab = self._create_history_tab()
        self.tab_widget.addTab(self.history_tab, "历史记录")
        
        layout.addWidget(self.tab_widget)
        
    def _create_suggestions_tab(self) -> QWidget:
        """创建建议标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 建议容器
        container = QWidget()
        self.suggestions_layout = QVBoxLayout(container)
        self.suggestions_layout.setSpacing(15)
        
        scroll.setWidget(container)
        layout.addWidget(scroll)
        
        return tab
    
    def _create_history_tab(self) -> QWidget:
        """创建历史记录标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 历史容器
        container = QWidget()
        self.history_layout = QVBoxLayout(container)
        self.history_layout.setSpacing(10)
        
        scroll.setWidget(container)
        layout.addWidget(scroll)
        
        return tab
    
    def _load_suggestions(self):
        """加载建议"""
        try:
            # 生成建议
            suggestions = self.advisor.generate_suggestions(self.user_id)
            
            # 清空现有建议
            while self.suggestions_layout.count():
                item = self.suggestions_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # 添加建议卡片
            if suggestions:
                for suggestion in suggestions:
                    card = SuggestionCard(suggestion, self._on_adopt_suggestion)
                    self.suggestions_layout.addWidget(card)
                
                # 添加弹性空间
                self.suggestions_layout.addStretch(1)
            else:
                # 没有建议
                no_suggestions_label = QLabel("🎉 太棒了！目前没有需要改进的地方。")
                no_suggestions_label.setFont(QFont('Microsoft YaHei', 12))
                no_suggestions_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                no_suggestions_label.setStyleSheet("color: #4CAF50; padding: 50px;")
                self.suggestions_layout.addWidget(no_suggestions_label)
            
            # 加载历史记录
            self._load_history()
            
        except Exception as e:
            QMessageBox.warning(self, "错误", f"加载建议失败: {str(e)}")
    
    def _load_history(self):
        """加载历史记录"""
        try:
            # 获取历史记录
            history = self.advisor.get_suggestion_history(self.user_id, limit=20)
            
            # 清空现有历史
            while self.history_layout.count():
                item = self.history_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            
            # 添加历史记录
            if history:
                for record in history:
                    history_card = self._create_history_card(record)
                    self.history_layout.addWidget(history_card)
                
                # 添加弹性空间
                self.history_layout.addStretch(1)
            else:
                # 没有历史记录
                no_history_label = QLabel("暂无历史记录")
                no_history_label.setFont(QFont('Microsoft YaHei', 12))
                no_history_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                no_history_label.setStyleSheet("color: #999; padding: 50px;")
                self.history_layout.addWidget(no_history_label)
                
        except Exception as e:
            print(f"加载历史记录失败: {e}")
    
    def _create_history_card(self, record: Dict) -> QFrame:
        """创建历史记录卡片"""
        card = QFrame()
        card.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        card.setStyleSheet("""
            QFrame {
                background-color: #F5F5F5;
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                padding: 10px;
            }
        """)
        
        layout = QHBoxLayout(card)
        
        # 建议ID
        id_label = QLabel(record['suggestion_id'])
        id_label.setFont(QFont('Microsoft YaHei', 10, QFont.Weight.Bold))
        layout.addWidget(id_label)
        
        layout.addStretch()
        
        # 采纳时间 - 使用统一的时间工具
        adopted_time = parse_utc_time(record['adopted_at'])
        time_label = QLabel(f"采纳于: {format_beijing_time_short(adopted_time)}")
        time_label.setFont(QFont('Microsoft YaHei', 9))
        time_label.setStyleSheet("color: #666;")
        layout.addWidget(time_label)
        
        # 状态标签
        status_label = QLabel("✓ 已采纳")
        status_label.setFont(QFont('Microsoft YaHei', 9))
        status_label.setStyleSheet("""
            background-color: #4CAF50;
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
        """)
        layout.addWidget(status_label)
        
        return card
    
    def _on_adopt_suggestion(self, suggestion: Dict):
        """采纳建议"""
        try:
            # 标记为已采纳
            success = self.advisor.mark_suggestion_adopted(self.user_id, suggestion['id'])
            
            if success:
                QMessageBox.information(
                    self, "成功",
                    f"已标记建议「{suggestion['title']}」为已采纳！\n\n继续保持良好的学习习惯。"
                )
                # 刷新显示
                self._load_suggestions()
            else:
                QMessageBox.warning(self, "失败", "标记建议失败，请重试。")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"操作失败: {str(e)}")
    
    def closeEvent(self, event):
        """关闭事件"""
        self.refresh_timer.stop()
        super().closeEvent(event)


if __name__ == '__main__':
    """测试代码"""
    import sys
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    # 使用测试数据库
    db = DatabaseManager()
    
    # 假设用户ID为1
    window = AIAdvisorWindow(db, user_id=1)
    window.show()
    
    sys.exit(app.exec())
