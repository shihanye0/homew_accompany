"""
统计分析窗口
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QComboBox, QDateEdit, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QProgressDialog,
    QFrame, QScrollArea, QFileDialog
)
from PyQt6.QtCore import Qt, QDate, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from analysis.statistics_calculator import StatisticsCalculator
from analysis.chart_generator import ChartGenerator
from analysis.report_generator import ReportGenerator


class StatisticsWorker(QThread):
    """统计计算工作线程"""
    
    finished = pyqtSignal(dict)  # 完成信号
    error = pyqtSignal(str)  # 错误信号
    
    def __init__(self, calculator, user_id, stat_type, params):
        super().__init__()
        self.calculator = calculator
        self.user_id = user_id
        self.stat_type = stat_type
        self.params = params
    
    def run(self):
        """执行统计计算"""
        try:
            if self.stat_type == 'daily':
                stats = self.calculator.calculate_daily_stats(
                    self.user_id, self.params['date'])
            elif self.stat_type == 'weekly':
                stats = self.calculator.calculate_weekly_stats(
                    self.user_id, self.params['year'], self.params['week'])
            elif self.stat_type == 'monthly':
                stats = self.calculator.calculate_monthly_stats(
                    self.user_id, self.params['year'], self.params['month'])
            else:
                raise ValueError(f"未知的统计类型: {self.stat_type}")
            
            self.finished.emit(stats)
        except Exception as e:
            self.error.emit(str(e))


class StatisticsWindow(QMainWindow):
    """统计分析窗口"""
    
    def __init__(self, user_info: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.user_info = user_info
        self.user_id = user_info.get('id', 1)
        
        # 创建计算器和生成器
        self.calculator = StatisticsCalculator()
        self.chart_generator = ChartGenerator()
        self.report_generator = ReportGenerator()
        
        # 当前统计数据
        self.current_stats = None
        self.current_charts = {}
        
        self._init_ui()
        
        # 默认加载今日统计
        self._load_daily_stats()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("学习统计分析")
        self.setMinimumSize(1200, 800)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # 顶部控制栏
        control_layout = self._create_control_bar()
        main_layout.addLayout(control_layout)
        
        # 关键指标卡片区域
        self.metrics_frame = self._create_metrics_cards()
        main_layout.addWidget(self.metrics_frame)
        
        # 图表展示区域
        self.charts_scroll = self._create_charts_area()
        main_layout.addWidget(self.charts_scroll, 1)
        
        # 底部按钮栏
        button_layout = self._create_button_bar()
        main_layout.addLayout(button_layout)
    
    def _create_control_bar(self) -> QHBoxLayout:
        """创建控制栏"""
        layout = QHBoxLayout()
        
        # 统计类型选择
        type_label = QLabel("统计类型:")
        type_label.setFont(QFont("Microsoft YaHei", 10))
        layout.addWidget(type_label)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["每日统计", "每周统计", "每月统计"])
        self.type_combo.setFont(QFont("Microsoft YaHei", 10))
        self.type_combo.currentIndexChanged.connect(self._on_type_changed)
        layout.addWidget(self.type_combo)
        
        layout.addSpacing(20)
        
        # 日期选择
        date_label = QLabel("日期:")
        date_label.setFont(QFont("Microsoft YaHei", 10))
        layout.addWidget(date_label)
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setFont(QFont("Microsoft YaHei", 10))
        layout.addWidget(self.date_edit)
        
        layout.addSpacing(20)
        
        # 查询按钮
        query_btn = QPushButton("查询")
        query_btn.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        query_btn.setStyleSheet("""
            QPushButton {
                background-color: #667eea;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #5568d3;
            }
            QPushButton:pressed {
                background-color: #4c5fc7;
            }
        """)
        query_btn.clicked.connect(self._on_query_clicked)
        layout.addWidget(query_btn)
        
        layout.addStretch(1)

        return layout

    def _create_metrics_cards(self) -> QFrame:
        """创建关键指标卡片"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        
        layout = QHBoxLayout(frame)
        layout.setSpacing(15)
        
        # 创建4个指标卡片
        self.duration_card = self._create_metric_card("学习时长", "0小时0分钟", "#2196F3")
        self.focus_card = self._create_metric_card("平均专注度", "0%", "#4CAF50")
        self.efficiency_card = self._create_metric_card("学习效率", "0分", "#FF9800")
        self.health_card = self._create_metric_card("健康状况", "0分", "#9C27B0")
        
        layout.addWidget(self.duration_card)
        layout.addWidget(self.focus_card)
        layout.addWidget(self.efficiency_card)
        layout.addWidget(self.health_card)
        
        return frame
    
    def _create_metric_card(self, title: str, value: str, color: str) -> QFrame:
        """创建单个指标卡片"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border-left: 4px solid {color};
                padding: 5px;
            }}
        """)
        card.setMinimumHeight(100)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 10, 15, 10)
        
        # 标题
        title_label = QLabel(title)
        title_label.setFont(QFont("Microsoft YaHei", 9))
        title_label.setStyleSheet("color: #666;")
        layout.addWidget(title_label)
        
        # 数值
        value_label = QLabel(value)
        value_label.setFont(QFont("Microsoft YaHei", 18, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setObjectName("value_label")
        layout.addWidget(value_label)
        
        layout.addStretch(1)
        
        return card
    
    def _create_charts_area(self) -> QScrollArea:
        """创建图表展示区域"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: white;
            }
        """)
        
        # 图表容器
        self.charts_widget = QWidget()
        self.charts_layout = QVBoxLayout(self.charts_widget)
        self.charts_layout.setSpacing(20)
        self.charts_layout.setContentsMargins(10, 10, 10, 10)
        
        # 添加提示标签
        tip_label = QLabel("📊 图表将在查询后显示")
        tip_label.setFont(QFont("Microsoft YaHei", 12))
        tip_label.setStyleSheet("color: #999; padding: 50px;")
        tip_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.charts_layout.addWidget(tip_label)
        
        scroll.setWidget(self.charts_widget)
        
        return scroll
    
    def _create_button_bar(self) -> QHBoxLayout:
        """创建底部按钮栏"""
        layout = QHBoxLayout()
        
        # 生成报告按钮
        report_btn = QPushButton("📄 生成报告")
        report_btn.setFont(QFont("Microsoft YaHei", 10))
        report_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        report_btn.clicked.connect(self._on_generate_report)
        report_btn.setEnabled(False)
        self.report_btn = report_btn
        layout.addWidget(report_btn)
        
        layout.addStretch(1)
        
        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.setFont(QFont("Microsoft YaHei", 10))
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 10px 25px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
        
        return layout
    
    def _on_type_changed(self, index: int):
        """统计类型改变"""
        # 根据类型调整日期选择器
        if index == 0:  # 每日
            self.date_edit.setDisplayFormat("yyyy-MM-dd")
        elif index == 1:  # 每周
            self.date_edit.setDisplayFormat("yyyy-'W'ww")
        else:  # 每月
            self.date_edit.setDisplayFormat("yyyy-MM")
    
    def _on_query_clicked(self):
        """查询按钮点击"""
        stat_type_index = self.type_combo.currentIndex()
        
        if stat_type_index == 0:
            self._load_daily_stats()
        elif stat_type_index == 1:
            self._load_weekly_stats()
        else:
            self._load_monthly_stats()
    
    def _load_daily_stats(self):
        """加载每日统计"""
        date = self.date_edit.date().toString("yyyy-MM-dd")
        
        # 显示进度对话框
        progress = QProgressDialog("正在加载统计数据...", None, 0, 0, self)
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        
        try:
            # 计算统计数据
            stats = self.calculator.calculate_daily_stats(self.user_id, date)
            self.current_stats = stats
            
            # 更新指标卡片
            self._update_metrics(stats)
            
            # 生成图表
            self._generate_daily_charts(date)
            
            # 显示图表
            self._display_charts()
            
            # 启用报告按钮
            self.report_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载统计数据失败: {str(e)}")
        finally:
            progress.close()
    
    def _load_weekly_stats(self):
        """加载每周统计"""
        date = self.date_edit.date()
        year = date.year()
        week = date.weekNumber()[0]
        
        progress = QProgressDialog("正在加载统计数据...", None, 0, 0, self)
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        
        try:
            stats = self.calculator.calculate_weekly_stats(self.user_id, year, week)
            self.current_stats = stats
            
            self._update_metrics(stats)
            self._generate_weekly_charts(stats)
            self._display_charts()
            
            self.report_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载统计数据失败: {str(e)}")
        finally:
            progress.close()
    
    def _load_monthly_stats(self):
        """加载每月统计"""
        date = self.date_edit.date()
        year = date.year()
        month = date.month()
        
        progress = QProgressDialog("正在加载统计数据...", None, 0, 0, self)
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        
        try:
            stats = self.calculator.calculate_monthly_stats(self.user_id, year, month)
            self.current_stats = stats
            
            self._update_metrics(stats)
            self._generate_monthly_charts(stats)
            self._display_charts()
            
            self.report_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载统计数据失败: {str(e)}")
        finally:
            progress.close()
    
    def _update_metrics(self, stats: Dict[str, Any]):
        """更新指标卡片"""
        # 学习时长
        duration = stats.get('total_duration', 0)
        hours = duration // 3600
        minutes = (duration % 3600) // 60
        duration_text = f"{hours}小时{minutes}分钟"
        self.duration_card.findChild(QLabel, "value_label").setText(duration_text)
        
        # 平均专注度
        focus = stats.get('avg_focus_score', 0)
        self.focus_card.findChild(QLabel, "value_label").setText(f"{focus:.1f}%")
        
        # 学习效率
        efficiency = stats.get('efficiency_score', 0)
        self.efficiency_card.findChild(QLabel, "value_label").setText(f"{efficiency:.1f}分")
        
        # 健康状况
        health = stats.get('health_score', 0)
        self.health_card.findChild(QLabel, "value_label").setText(f"{health:.1f}分")
    
    def _generate_daily_charts(self, date: str):
        """生成每日图表"""
        self.current_charts = {}
        
        try:
            # 获取最近7天的专注度趋势
            end_date = date
            start_date = (datetime.strptime(date, '%Y-%m-%d') - timedelta(days=6)).strftime('%Y-%m-%d')
            
            focus_trend = self.calculator.get_focus_trend(self.user_id, start_date, end_date)
            if focus_trend:
                chart_path = self.chart_generator.generate_focus_trend_chart(
                    focus_trend, "最近7天专注度趋势")
                self.current_charts['focus_trend'] = chart_path
            
            # 获取时间分布
            time_dist = self.calculator.get_time_distribution(self.user_id, start_date, end_date)
            if time_dist:
                chart_path = self.chart_generator.generate_time_heatmap(
                    time_dist, "最近7天学习时间分布")
                self.current_charts['time_dist'] = chart_path
                
        except Exception as e:
            print(f"生成图表失败: {e}")
    
    def _generate_weekly_charts(self, stats: Dict[str, Any]):
        """生成每周图表"""
        self.current_charts = {}
        
        try:
            # 获取本周每日数据
            start_date = stats.get('start_date')
            end_date = stats.get('end_date')
            
            if start_date and end_date:
                focus_trend = self.calculator.get_focus_trend(self.user_id, start_date, end_date)
                if focus_trend:
                    chart_path = self.chart_generator.generate_focus_trend_chart(
                        focus_trend, "本周专注度趋势")
                    self.current_charts['focus_trend'] = chart_path
                
        except Exception as e:
            print(f"生成图表失败: {e}")
    
    def _generate_monthly_charts(self, stats: Dict[str, Any]):
        """生成每月图表"""
        self.current_charts = {}
        
        try:
            # 生成雷达图
            radar_data = {
                '专注度': stats.get('avg_focus_score', 0),
                '学习时长': min(100, (stats.get('total_duration', 0) / 3600 / 60) * 100),
                '姿态质量': max(0, 100 - stats.get('total_posture_alerts', 0) / 10),
                '持续性': min(100, (stats.get('study_days', 0) / 20) * 100),
                '健康状况': stats.get('health_score', 0)
            }
            
            chart_path = self.chart_generator.generate_radar_chart(
                radar_data, "本月学习质量评估")
            self.current_charts['radar'] = chart_path
            
        except Exception as e:
            print(f"生成图表失败: {e}")
    
    def _display_charts(self):
        """显示图表"""
        # 清空现有图表
        while self.charts_layout.count():
            item = self.charts_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 显示新图表
        if not self.current_charts:
            tip_label = QLabel("📊 暂无图表数据")
            tip_label.setFont(QFont("Microsoft YaHei", 12))
            tip_label.setStyleSheet("color: #999; padding: 50px;")
            tip_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.charts_layout.addWidget(tip_label)
            return
        
        for chart_name, chart_path in self.current_charts.items():
            if os.path.exists(chart_path):
                # 创建图表容器
                chart_frame = QFrame()
                chart_frame.setStyleSheet("""
                    QFrame {
                        background-color: white;
                        border-radius: 10px;
                        padding: 15px;
                    }
                """)
                
                chart_layout = QVBoxLayout(chart_frame)
                
                # 加载图片
                pixmap = QPixmap(chart_path)
                if not pixmap.isNull():
                    # 缩放图片以适应窗口
                    scaled_pixmap = pixmap.scaledToWidth(
                        1100, Qt.TransformationMode.SmoothTransformation)
                    
                    label = QLabel()
                    label.setPixmap(scaled_pixmap)
                    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    chart_layout.addWidget(label)
                
                self.charts_layout.addWidget(chart_frame)
        
        self.charts_layout.addStretch(1)
    
    def _on_generate_report(self):
        """生成报告"""
        if not self.current_stats:
            QMessageBox.warning(self, "提示", "请先查询统计数据")
            return
        
        progress = QProgressDialog("正在生成报告...", None, 0, 0, self)
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        
        try:
            stat_type_index = self.type_combo.currentIndex()
            
            if stat_type_index == 0:  # 每日
                report_path = self.report_generator.generate_daily_report(
                    self.user_info, self.current_stats, self.current_charts)
            elif stat_type_index == 1:  # 每周
                # TODO: 获取每日数据
                report_path = self.report_generator.generate_weekly_report(
                    self.user_info, self.current_stats, [], self.current_charts)
            else:  # 每月
                # TODO: 获取每周数据
                report_path = self.report_generator.generate_monthly_report(
                    self.user_info, self.current_stats, [], self.current_charts)
            
            progress.close()
            
            # 询问是否打开报告
            reply = QMessageBox.question(
                self, "报告生成成功",
                f"报告已生成:\n{report_path}\n\n是否在浏览器中打开?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                import webbrowser
                webbrowser.open(report_path)
                
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "错误", f"生成报告失败: {str(e)}")
