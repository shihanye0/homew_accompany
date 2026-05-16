"""
学习成就窗口
显示成就徽章、进度和统计
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QScrollArea, QGridLayout, QProgressBar,
    QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime
from typing import Optional, List, Dict
from ..core.achievement_manager import AchievementManager
from ..data.local_db import LocalDatabase
from ..utils.time_utils import parse_utc_time, format_beijing_time_short


class AchievementCard(QFrame):
    """成就卡片组件"""
    
    def __init__(self, achievement: Dict, parent=None):
        super().__init__(parent)
        self.achievement = achievement
        self._init_ui()
        
    def _init_ui(self):
        """初始化UI"""
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setLineWidth(2)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # 图标和名称
        header_layout = QHBoxLayout()
        
        icon_label = QLabel(self.achievement['icon'])
        icon_label.setFont(QFont('Arial', 32))
        header_layout.addWidget(icon_label)
        
        name_label = QLabel(self.achievement['name'])
        name_label.setFont(QFont('Microsoft YaHei', 12, QFont.Weight.Bold))
        header_layout.addWidget(name_label, 1)
        
        layout.addLayout(header_layout)
        
        # 描述
        desc_label = QLabel(self.achievement['description'])
        desc_label.setFont(QFont('Microsoft YaHei', 9))
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        # 进度条
        if not self.achievement['unlocked']:
            progress_bar = QProgressBar()
            progress_bar.setMaximum(100)
            progress_bar.setValue(int(self.achievement['progress'] * 100))
            progress_bar.setFormat(f"{int(self.achievement['progress'] * 100)}%")
            layout.addWidget(progress_bar)
        else:
            # 解锁时间 - 使用统一的时间工具
            if self.achievement['unlocked_at']:
                unlocked_time = parse_utc_time(self.achievement['unlocked_at'])
                time_label = QLabel(f"解锁于: {format_beijing_time_short(unlocked_time)}")
                time_label.setFont(QFont('Microsoft YaHei', 8))
                time_label.setStyleSheet("color: green;")
                layout.addWidget(time_label)
        
        # 点数
        points_label = QLabel(f"🏅 {self.achievement['points']} 点")
        points_label.setFont(QFont('Microsoft YaHei', 9, QFont.Weight.Bold))
        points_label.setStyleSheet("color: #FF6B35;")
        layout.addWidget(points_label)
        
        # 设置样式
        if self.achievement['unlocked']:
            self.setStyleSheet("""
                AchievementCard {
                    background-color: #E8F5E9;
                    border: 2px solid #4CAF50;
                    border-radius: 8px;
                }
            """)
        else:
            self.setStyleSheet("""
                AchievementCard {
                    background-color: #F5F5F5;
                    border: 2px solid #BDBDBD;
                    border-radius: 8px;
                }
            """)


class AchievementWindow(QWidget):
    """学习成就窗口"""
    
    achievement_unlocked = pyqtSignal(dict)  # 成就解锁信号
    
    def __init__(self, db: LocalDatabase, user_id: int, parent=None):
        super().__init__(parent)
        self.db = db
        self.user_id = user_id
        self.achievement_manager = AchievementManager(db)
        
        self.setWindowTitle("学习成就")
        self.setMinimumSize(900, 700)
        
        self._init_ui()
        self._load_data()
        
        # 定时检查新成就
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self._check_new_achievements)
        self.check_timer.start(60000)  # 每分钟检查一次
        
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 标题和统计
        header_layout = QHBoxLayout()
        
        title_label = QLabel("🏆 学习成就")
        title_label.setFont(QFont('Microsoft YaHei', 16, QFont.Weight.Bold))
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # 总点数
        self.points_label = QLabel("总点数: 0")
        self.points_label.setFont(QFont('Microsoft YaHei', 12, QFont.Weight.Bold))
        self.points_label.setStyleSheet("color: #FF6B35;")
        header_layout.addWidget(self.points_label)
        
        # 解锁数量
        self.unlocked_label = QLabel("已解锁: 0/0")
        self.unlocked_label.setFont(QFont('Microsoft YaHei', 12))
        header_layout.addWidget(self.unlocked_label)
        
        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setFont(QFont('Microsoft YaHei', 10))
        refresh_btn.clicked.connect(self._load_data)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # 标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont('Microsoft YaHei', 10))
        
        # 全部成就标签页
        self.all_tab = self._create_achievements_tab()
        self.tab_widget.addTab(self.all_tab, "全部成就")
        
        # 按类别的标签页
        self.category_tabs = {}
        categories = ["时长", "连续", "专注", "改进", "里程碑"]
        for category in categories:
            tab = self._create_achievements_tab()
            self.category_tabs[category] = tab
            self.tab_widget.addTab(tab, category)
        
        layout.addWidget(self.tab_widget)
        
    def _create_achievements_tab(self) -> QWidget:
        """创建成就标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 成就网格容器
        container = QWidget()
        grid_layout = QGridLayout(container)
        grid_layout.setSpacing(15)
        
        scroll.setWidget(container)
        layout.addWidget(scroll)
        
        # 保存引用
        tab.grid_layout = grid_layout
        tab.container = container
        
        return tab
    
    def _load_data(self):
        """加载数据"""
        try:
            # 获取所有成就
            achievements = self.achievement_manager.check_all_achievements(self.user_id)
            
            # 更新统计
            total_points = self.achievement_manager.get_total_points(self.user_id)
            unlocked_count = len([a for a in achievements if a['unlocked']])
            total_count = len(achievements)
            
            self.points_label.setText(f"总点数: {total_points}")
            self.unlocked_label.setText(f"已解锁: {unlocked_count}/{total_count}")
            
            # 按类别分组
            by_category = self.achievement_manager.get_achievements_by_category(self.user_id)
            
            # 更新全部成就标签页
            self._update_tab(self.all_tab, achievements)
            
            # 更新各类别标签页
            for category, tab in self.category_tabs.items():
                category_achievements = by_category.get(category, [])
                self._update_tab(tab, category_achievements)
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"加载数据失败: {str(e)}")
    
    def _update_tab(self, tab: QWidget, achievements: List[Dict]):
        """更新标签页内容"""
        # 清空现有内容
        grid_layout = tab.grid_layout
        while grid_layout.count():
            item = grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 添加成就卡片
        row = 0
        col = 0
        max_cols = 3
        
        # 先显示已解锁的
        unlocked = [a for a in achievements if a['unlocked']]
        locked = [a for a in achievements if not a['unlocked']]
        
        for achievement in unlocked + locked:
            card = AchievementCard(achievement)
            grid_layout.addWidget(card, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        # 添加弹性空间
        grid_layout.setRowStretch(row + 1, 1)
    
    def _check_new_achievements(self):
        """检查新解锁的成就"""
        try:
            newly_unlocked = self.achievement_manager.check_and_unlock_new_achievements(self.user_id)
            
            for achievement in newly_unlocked:
                # 发送信号
                self.achievement_unlocked.emit(achievement)
                
                # 显示通知
                self._show_unlock_notification(achievement)
            
            # 如果有新成就，刷新显示
            if newly_unlocked:
                self._load_data()
                
        except Exception as e:
            print(f"检查成就失败: {e}")
    
    def _show_unlock_notification(self, achievement: Dict):
        """显示成就解锁通知"""
        msg = QMessageBox(self)
        msg.setWindowTitle("🎉 成就解锁！")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(f"{achievement['icon']} {achievement['name']}")
        msg.setInformativeText(f"{achievement['description']}\n\n获得 {achievement['points']} 点成就点数！")
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.setFont(QFont('Microsoft YaHei', 10))
        msg.exec()
    
    def closeEvent(self, event):
        """关闭事件"""
        self.check_timer.stop()
        super().closeEvent(event)


if __name__ == '__main__':
    """测试代码"""
    import sys
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    # 使用测试数据库
    db = LocalDatabase()
    
    # 假设用户ID为1
    window = AchievementWindow(db, user_id=1)
    window.show()
    
    sys.exit(app.exec())
