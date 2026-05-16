"""
异常行为分析窗口
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QTabWidget, QWidget, QDateEdit, QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from analysis.behavior_analyzer import BehaviorAnalyzer
from utils.paths import get_database_file
from utils.time_utils import parse_utc_time, format_beijing_time_full


class BehaviorAnalysisWindow(QDialog):
    """异常行为分析窗口"""

    def __init__(self, user_info: dict, parent=None):
        super().__init__(parent)
        self.user_info = user_info
        self.analyzer = BehaviorAnalyzer(str(get_database_file()))

        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False

        self.init_ui()
        self.load_data()

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("异常行为分析")
        self.setGeometry(100, 100, 1200, 800)

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 标题
        title_label = QLabel("📊 异常行为分析")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)

        # 时间筛选
        filter_layout = self._create_filter_layout()
        layout.addLayout(filter_layout)

        # 标签页
        self.tab_widget = QTabWidget()

        # Tab 1: 概览
        overview_tab = self._create_overview_tab()
        self.tab_widget.addTab(overview_tab, "概览")

        # Tab 2: 类型分布
        distribution_tab = self._create_distribution_tab()
        self.tab_widget.addTab(distribution_tab, "类型分布")

        # Tab 3: 时间趋势
        trend_tab = self._create_trend_tab()
        self.tab_widget.addTab(trend_tab, "时间趋势")

        # Tab 4: 详细列表
        details_tab = self._create_details_tab()
        self.tab_widget.addTab(details_tab, "详细列表")

        layout.addWidget(self.tab_widget)

        # 关闭按钮
        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button, alignment=Qt.AlignmentFlag.AlignRight)

        self.setLayout(layout)

    def _create_scrollable_tab(self, content_widget: QWidget) -> QWidget:
        """将内容包装为可滚动区域"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content_widget)
        return scroll
    
    def _create_filter_layout(self) -> QHBoxLayout:
        """创建筛选布局"""
        layout = QHBoxLayout()

        # 时间范围选择
        layout.addWidget(QLabel("时间范围:"))

        self.range_combo = QComboBox()
        self.range_combo.addItems([
            "今天", "最近7天", "最近30天", "自定义"
        ])
        self.range_combo.currentTextChanged.connect(self._on_range_changed)
        layout.addWidget(self.range_combo)

        # 自定义日期
        layout.addWidget(QLabel("从:"))
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setDate(QDate.currentDate().addDays(-7))
        self.start_date_edit.setEnabled(False)
        layout.addWidget(self.start_date_edit)

        layout.addWidget(QLabel("到:"))
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setEnabled(False)
        layout.addWidget(self.end_date_edit)

        # 刷新按钮
        refresh_button = QPushButton("🔄 刷新")
        refresh_button.clicked.connect(self.load_data)
        layout.addWidget(refresh_button)

        layout.addStretch(1)

        return layout
    
    def _create_overview_tab(self) -> QWidget:
        """创建概览标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 统计卡片
        stats_layout = QHBoxLayout()

        self.total_count_label = QLabel("总次数: 0")
        self.total_count_label.setStyleSheet("""
            QLabel {
                background-color: #e3f2fd;
                padding: 20px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        stats_layout.addWidget(self.total_count_label)

        self.avg_duration_label = QLabel("平均时长: 0秒")
        self.avg_duration_label.setStyleSheet("""
            QLabel {
                background-color: #fff3e0;
                padding: 20px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        stats_layout.addWidget(self.avg_duration_label)

        self.most_common_label = QLabel("最常见: 无")
        self.most_common_label.setStyleSheet("""
            QLabel {
                background-color: #fce4ec;
                padding: 20px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        stats_layout.addWidget(self.most_common_label)

        layout.addLayout(stats_layout)

        # Top 5 异常行为
        layout.addWidget(QLabel("最常见异常行为 Top 5:"))

        self.top_table = QTableWidget()
        self.top_table.setColumnCount(4)
        self.top_table.setHorizontalHeaderLabels(["排名", "类型", "次数", "占比"])
        self.top_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.top_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.top_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.top_table)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)
    
    def _create_distribution_tab(self) -> QWidget:
        """创建类型分布标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)

        # 饼图
        self.distribution_figure = Figure(figsize=(10, 6))
        self.distribution_canvas = FigureCanvas(self.distribution_figure)
        layout.addWidget(self.distribution_canvas)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    def _create_trend_tab(self) -> QWidget:
        """创建时间趋势标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 时间间隔选择
        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("时间间隔:"))

        self.interval_combo = QComboBox()
        self.interval_combo.addItems(["小时", "天", "周"])
        self.interval_combo.currentTextChanged.connect(self._on_interval_changed)
        interval_layout.addWidget(self.interval_combo)
        interval_layout.addStretch(1)

        layout.addLayout(interval_layout)

        # 折线图
        self.trend_figure = Figure(figsize=(10, 6))
        self.trend_canvas = FigureCanvas(self.trend_figure)
        layout.addWidget(self.trend_canvas)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    def _create_details_tab(self) -> QWidget:
        """创建详细列表标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 类型过滤
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("类型过滤:"))

        self.type_filter_combo = QComboBox()
        self.type_filter_combo.addItem("全部")
        self.type_filter_combo.currentTextChanged.connect(self._on_type_filter_changed)
        filter_layout.addWidget(self.type_filter_combo)
        filter_layout.addStretch(1)

        layout.addLayout(filter_layout)

        # 详细表格
        self.details_table = QTableWidget()
        self.details_table.setColumnCount(5)
        self.details_table.setHorizontalHeaderLabels([
            "时间", "类型", "严重程度", "持续时长(秒)", "备注"
        ])
        self.details_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.details_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.details_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.details_table)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)
    
    def _on_range_changed(self, text: str):
        """时间范围变更"""
        if text == "自定义":
            self.start_date_edit.setEnabled(True)
            self.end_date_edit.setEnabled(True)
        else:
            self.start_date_edit.setEnabled(False)
            self.end_date_edit.setEnabled(False)
    
    def _on_interval_changed(self, text: str):
        """时间间隔变更"""
        self.load_trend_data()
    
    def _on_type_filter_changed(self, text: str):
        """类型过滤变更"""
        self.load_details_data()
    
    def get_date_range(self) -> tuple:
        """获取日期范围"""
        range_text = self.range_combo.currentText()
        
        if range_text == "今天":
            start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = datetime.now()
        elif range_text == "最近7天":
            start_date = datetime.now() - timedelta(days=7)
            end_date = datetime.now()
        elif range_text == "最近30天":
            start_date = datetime.now() - timedelta(days=30)
            end_date = datetime.now()
        else:  # 自定义
            start_qdate = self.start_date_edit.date()
            end_qdate = self.end_date_edit.date()
            start_date = datetime(start_qdate.year(), start_qdate.month(), start_qdate.day())
            end_date = datetime(end_qdate.year(), end_qdate.month(), end_qdate.day(), 23, 59, 59)
        
        return start_date, end_date
    
    def load_data(self):
        """加载所有数据"""
        try:
            self.load_overview_data()
            self.load_distribution_data()
            self.load_trend_data()
            self.load_details_data()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载数据失败: {str(e)}")
    
    def load_overview_data(self):
        """加载概览数据"""
        start_date, end_date = self.get_date_range()
        
        # 获取统计数据
        stats = self.analyzer.get_behavior_statistics(start_date, end_date)
        
        self.total_count_label.setText(f"总次数: {stats['total_count']}")
        self.avg_duration_label.setText(f"平均时长: {stats['avg_duration']:.1f}秒")
        self.most_common_label.setText(
            f"最常见: {stats['most_common'] or '无'} ({stats['most_common_count']}次)"
        )
        
        # 获取Top 5
        top_behaviors = self.analyzer.get_top_behaviors(5, start_date, end_date)
        
        self.top_table.setRowCount(len(top_behaviors))
        for i, behavior in enumerate(top_behaviors):
            self.top_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.top_table.setItem(i, 1, QTableWidgetItem(behavior['type']))
            self.top_table.setItem(i, 2, QTableWidgetItem(str(behavior['count'])))
            self.top_table.setItem(i, 3, QTableWidgetItem(f"{behavior['percentage']:.1f}%"))
    
    def load_distribution_data(self):
        """加载类型分布数据"""
        start_date, end_date = self.get_date_range()
        
        distribution = self.analyzer.get_behavior_type_distribution(start_date, end_date)
        
        if not distribution:
            self.distribution_figure.clear()
            ax = self.distribution_figure.add_subplot(111)
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=16)
            self.distribution_canvas.draw()
            return
        
        # 绘制饼图
        self.distribution_figure.clear()
        ax = self.distribution_figure.add_subplot(111)
        
        labels = list(distribution.keys())
        sizes = list(distribution.values())
        colors = plt.cm.Set3(range(len(labels)))
        
        ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
               startangle=90, textprops={'fontsize': 10})
        ax.set_title('异常行为类型分布', fontsize=14, fontweight='bold')
        ax.axis('equal')
        
        self.distribution_canvas.draw()
    
    def load_trend_data(self):
        """加载时间趋势数据"""
        start_date, end_date = self.get_date_range()
        
        # 获取时间间隔
        interval_text = self.interval_combo.currentText()
        interval_map = {"小时": "hour", "天": "day", "周": "week"}
        interval = interval_map.get(interval_text, "hour")
        
        trend_data = self.analyzer.get_behavior_time_trend(start_date, end_date, interval)
        
        if not trend_data:
            self.trend_figure.clear()
            ax = self.trend_figure.add_subplot(111)
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=16)
            self.trend_canvas.draw()
            return
        
        # 绘制折线图
        self.trend_figure.clear()
        ax = self.trend_figure.add_subplot(111)
        
        times = [item[0] for item in trend_data]
        counts = [item[1] for item in trend_data]
        
        ax.plot(times, counts, marker='o', linestyle='-', linewidth=2, markersize=6)
        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('异常次数', fontsize=12)
        ax.set_title('异常行为时间趋势', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 旋转x轴标签
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        self.trend_figure.tight_layout()
        self.trend_canvas.draw()
    
    def load_details_data(self):
        """加载详细列表数据"""
        start_date, end_date = self.get_date_range()
        
        # 获取类型过滤
        type_filter = self.type_filter_combo.currentText()
        event_type = None if type_filter == "全部" else type_filter
        
        details = self.analyzer.get_behavior_details(start_date, end_date, event_type, 100)
        
        # 更新类型过滤下拉框
        if self.type_filter_combo.count() == 1:  # 只有"全部"
            distribution = self.analyzer.get_behavior_type_distribution(start_date, end_date)
            for type_name in distribution.keys():
                self.type_filter_combo.addItem(type_name)
        
        # 填充表格
        self.details_table.setRowCount(len(details))
        for i, detail in enumerate(details):
            # 时间 - 使用统一的时间工具
            timestamp = parse_utc_time(detail['timestamp'])
            time_str = format_beijing_time_full(timestamp)
            self.details_table.setItem(i, 0, QTableWidgetItem(time_str))
            
            # 类型
            self.details_table.setItem(i, 1, QTableWidgetItem(detail['type']))
            
            # 严重程度
            self.details_table.setItem(i, 2, QTableWidgetItem(detail['severity']))
            
            # 持续时长
            self.details_table.setItem(i, 3, QTableWidgetItem(str(detail['duration'])))
            
            # 备注
            self.details_table.setItem(i, 4, QTableWidgetItem(detail['metadata'] or ''))
