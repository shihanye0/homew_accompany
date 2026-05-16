"""
数据管理对话框
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                              QWidget, QLabel, QPushButton, QTableWidget,
                              QTableWidgetItem, QFileDialog, QMessageBox,
                              QDateEdit, QComboBox, QSpinBox, QGroupBox,
                              QProgressDialog, QHeaderView, QScrollArea)
from PyQt6.QtCore import Qt, QDate, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from data.data_exporter import DataExporter
from data.data_backup import DataBackup
from data.data_cleaner import DataCleaner
from data.local_db import DatabaseManager


class DataManagementDialog(QDialog):
    """数据管理对话框"""

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db = DatabaseManager()
        self.exporter = DataExporter(self.db)
        self.backup_manager = DataBackup(self.db)
        self.cleaner = DataCleaner(self.db)

        self._init_ui()
        self._load_data()

    def _create_scrollable_tab(self, content_widget: QWidget) -> QWidget:
        """将内容包装为可滚动区域"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content_widget)
        return scroll

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("数据管理")
        self.setMinimumSize(900, 600)

        # 创建标签页
        tab_widget = QTabWidget()
        tab_widget.addTab(self._create_export_tab(), "数据导出")
        tab_widget.addTab(self._create_backup_tab(), "数据备份")
        tab_widget.addTab(self._create_cleanup_tab(), "数据清理")
        tab_widget.addTab(self._create_storage_tab(), "存储信息")

        # 底部按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch(1)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)

        # 主布局
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        layout.addWidget(tab_widget)
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def _create_export_tab(self) -> QWidget:
        """创建数据导出标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 导出设置组
        settings_group = QGroupBox("导出设置")
        settings_layout = QVBoxLayout()

        # 日期范围
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("日期范围:"))

        self.export_start_date = QDateEdit()
        self.export_start_date.setCalendarPopup(True)
        self.export_start_date.setDate(QDate.currentDate().addDays(-30))
        date_layout.addWidget(self.export_start_date)

        date_layout.addWidget(QLabel("至"))

        self.export_end_date = QDateEdit()
        self.export_end_date.setCalendarPopup(True)
        self.export_end_date.setDate(QDate.currentDate())
        date_layout.addWidget(self.export_end_date)

        date_layout.addStretch(1)
        settings_layout.addLayout(date_layout)

        # 导出格式
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("导出格式:"))

        self.export_format = QComboBox()
        self.export_format.addItems(["CSV (会话数据)", "Excel (完整数据)", "CSV (统计数据)"])
        format_layout.addWidget(self.export_format)
        format_layout.addStretch(1)
        settings_layout.addLayout(format_layout)

        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        # 数据预览
        preview_group = QGroupBox("数据预览")
        preview_layout = QVBoxLayout()

        self.export_summary_label = QLabel("选择日期范围后显示数据摘要")
        preview_layout.addWidget(self.export_summary_label)

        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)

        # 导出按钮
        export_btn = QPushButton("导出数据")
        export_btn.clicked.connect(self._export_data)
        layout.addWidget(export_btn)

        # 连接信号
        self.export_start_date.dateChanged.connect(self._update_export_summary)
        self.export_end_date.dateChanged.connect(self._update_export_summary)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)
    
    def _create_backup_tab(self) -> QWidget:
        """创建数据备份标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 备份操作组
        operations_group = QGroupBox("备份操作")
        operations_layout = QHBoxLayout()

        create_backup_btn = QPushButton("创建备份")
        create_backup_btn.clicked.connect(self._create_backup)
        operations_layout.addWidget(create_backup_btn)

        restore_backup_btn = QPushButton("恢复备份")
        restore_backup_btn.clicked.connect(self._restore_backup)
        operations_layout.addWidget(restore_backup_btn)

        delete_backup_btn = QPushButton("删除备份")
        delete_backup_btn.clicked.connect(self._delete_backup)
        operations_layout.addWidget(delete_backup_btn)

        operations_layout.addStretch(1)
        operations_group.setLayout(operations_layout)
        layout.addWidget(operations_group)

        # 备份列表
        list_group = QGroupBox("备份列表")
        list_layout = QVBoxLayout()

        self.backup_table = QTableWidget()
        self.backup_table.setColumnCount(5)
        self.backup_table.setHorizontalHeaderLabels([
            "ID", "备份时间", "类型", "文件大小", "状态"
        ])
        self.backup_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.backup_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.backup_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        list_layout.addWidget(self.backup_table)

        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    def _create_cleanup_tab(self) -> QWidget:
        """创建数据清理标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 清理选项组
        options_group = QGroupBox("清理选项")
        options_layout = QVBoxLayout()

        # 清理已同步数据
        synced_layout = QHBoxLayout()
        synced_layout.addWidget(QLabel("清理已同步数据（保留最近N天）:"))
        self.synced_days = QSpinBox()
        self.synced_days.setRange(7, 365)
        self.synced_days.setValue(30)
        self.synced_days.setSuffix(" 天")
        synced_layout.addWidget(self.synced_days)
        clean_synced_btn = QPushButton("清理")
        clean_synced_btn.clicked.connect(self._clean_synced_data)
        synced_layout.addWidget(clean_synced_btn)
        synced_layout.addStretch(1)
        options_layout.addLayout(synced_layout)

        # 清理所有旧数据
        old_layout = QHBoxLayout()
        old_layout.addWidget(QLabel("清理所有旧数据（保留最近N天）:"))
        self.old_days = QSpinBox()
        self.old_days.setRange(30, 365)
        self.old_days.setValue(90)
        self.old_days.setSuffix(" 天")
        old_layout.addWidget(self.old_days)
        clean_old_btn = QPushButton("清理")
        clean_old_btn.clicked.connect(self._clean_old_data)
        old_layout.addWidget(clean_old_btn)
        old_layout.addStretch(1)
        options_layout.addLayout(old_layout)

        # 清理未完成会话
        incomplete_layout = QHBoxLayout()
        incomplete_layout.addWidget(QLabel("清理未完成的会话:"))
        clean_incomplete_btn = QPushButton("清理")
        clean_incomplete_btn.clicked.connect(self._clean_incomplete_sessions)
        incomplete_layout.addWidget(clean_incomplete_btn)
        incomplete_layout.addStretch(1)
        options_layout.addLayout(incomplete_layout)

        # 优化数据库
        vacuum_layout = QHBoxLayout()
        vacuum_layout.addWidget(QLabel("优化数据库（VACUUM）:"))
        vacuum_btn = QPushButton("优化")
        vacuum_btn.clicked.connect(self._vacuum_database)
        vacuum_layout.addWidget(vacuum_btn)
        vacuum_layout.addStretch(1)
        options_layout.addLayout(vacuum_layout)

        options_group.setLayout(options_layout)
        layout.addWidget(options_group)

        # 危险操作组
        danger_group = QGroupBox("危险操作")
        danger_layout = QVBoxLayout()

        warning_label = QLabel("⚠️ 以下操作将永久删除数据，无法恢复！")
        warning_label.setStyleSheet("color: red; font-weight: bold;")
        danger_layout.addWidget(warning_label)

        clear_all_btn = QPushButton("清空所有数据")
        clear_all_btn.setStyleSheet("background-color: #ff4444; color: white;")
        clear_all_btn.clicked.connect(self._clear_all_data)
        danger_layout.addWidget(clear_all_btn)

        danger_group.setLayout(danger_layout)
        layout.addWidget(danger_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)

    def _create_storage_tab(self) -> QWidget:
        """创建存储信息标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # 存储信息组
        info_group = QGroupBox("存储统计")
        info_layout = QVBoxLayout()

        self.storage_info_label = QLabel()
        self.storage_info_label.setFont(QFont("Consolas", 10))
        info_layout.addWidget(self.storage_info_label)

        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self._update_storage_info)
        info_layout.addWidget(refresh_btn)

        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        layout.addStretch(1)
        widget.setLayout(layout)
        return self._create_scrollable_tab(widget)
    
    def _load_data(self):
        """加载数据"""
        self._update_export_summary()
        self._load_backup_list()
        self._update_storage_info()
    
    def _update_export_summary(self):
        """更新导出摘要"""
        start_date = self.export_start_date.date().toString("yyyy-MM-dd")
        end_date = self.export_end_date.date().toString("yyyy-MM-dd")
        
        summary = self.exporter.get_export_summary(self.user_id, start_date, end_date)
        
        text = f"""
数据摘要:
- 学习会话: {summary['session_count']} 条
- 行为事件: {summary['event_count']} 条
- 专注度记录: {summary['focus_count']} 条
- 日期范围: {start_date} 至 {end_date}
        """.strip()
        
        self.export_summary_label.setText(text)
    
    def _export_data(self):
        """导出数据"""
        format_index = self.export_format.currentIndex()
        start_date = self.export_start_date.date().toString("yyyy-MM-dd")
        end_date = self.export_end_date.date().toString("yyyy-MM-dd")
        
        # 选择保存路径
        if format_index == 0:  # CSV (会话)
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出会话数据", f"sessions_{start_date}_{end_date}.csv",
                "CSV Files (*.csv)"
            )
            if file_path:
                success = self.exporter.export_sessions_to_csv(
                    self.user_id, start_date, end_date, file_path
                )
        elif format_index == 1:  # Excel (完整)
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出完整数据", f"data_{start_date}_{end_date}.xlsx",
                "Excel Files (*.xlsx)"
            )
            if file_path:
                success = self.exporter.export_to_excel(
                    self.user_id, start_date, end_date, file_path
                )
        else:  # CSV (统计)
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出统计数据", f"statistics_{start_date}_{end_date}.csv",
                "CSV Files (*.csv)"
            )
            if file_path:
                success = self.exporter.export_statistics(
                    self.user_id, start_date, end_date, file_path
                )
        
        if file_path:
            if success:
                QMessageBox.information(self, "成功", f"数据已导出到:\n{file_path}")
            else:
                QMessageBox.warning(self, "失败", "数据导出失败，请查看控制台日志")
    
    def _load_backup_list(self):
        """加载备份列表"""
        backups = self.backup_manager.list_backups(self.user_id)
        
        self.backup_table.setRowCount(len(backups))
        
        for i, backup in enumerate(backups):
            self.backup_table.setItem(i, 0, QTableWidgetItem(str(backup['id'])))
            self.backup_table.setItem(i, 1, QTableWidgetItem(backup['backup_date']))
            self.backup_table.setItem(i, 2, QTableWidgetItem(
                "手动" if backup['backup_type'] == 'manual' else "自动"
            ))
            
            size_mb = backup.get('file_size_mb', 0)
            self.backup_table.setItem(i, 3, QTableWidgetItem(f"{size_mb:.2f} MB"))
            
            status = "存在" if backup.get('exists', False) else "已删除"
            self.backup_table.setItem(i, 4, QTableWidgetItem(status))
    
    def _create_backup(self):
        """创建备份"""
        reply = QMessageBox.question(
            self, "确认", "确定要创建数据备份吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            backup_path = self.backup_manager.create_backup(self.user_id, 'manual', '手动备份')
            
            if backup_path:
                QMessageBox.information(self, "成功", f"备份创建成功:\n{backup_path}")
                self._load_backup_list()
            else:
                QMessageBox.warning(self, "失败", "备份创建失败，请查看控制台日志")
    
    def _restore_backup(self):
        """恢复备份"""
        selected_rows = self.backup_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择要恢复的备份")
            return
        
        backup_id = int(self.backup_table.item(selected_rows[0].row(), 0).text())
        
        # 获取备份路径
        backups = self.backup_manager.list_backups(self.user_id)
        backup = next((b for b in backups if b['id'] == backup_id), None)
        
        if not backup:
            QMessageBox.warning(self, "错误", "备份记录不存在")
            return
        
        if not backup.get('exists', False):
            QMessageBox.warning(self, "错误", "备份文件不存在")
            return
        
        reply = QMessageBox.warning(
            self, "警告", 
            "恢复备份将覆盖当前所有数据！\n\n确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self.backup_manager.restore_backup(backup['backup_path'], self.user_id)
            
            if success:
                QMessageBox.information(self, "成功", "数据恢复成功！\n请重启应用程序。")
                self.accept()
            else:
                QMessageBox.warning(self, "失败", "数据恢复失败，请查看控制台日志")
    
    def _delete_backup(self):
        """删除备份"""
        selected_rows = self.backup_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择要删除的备份")
            return
        
        backup_id = int(self.backup_table.item(selected_rows[0].row(), 0).text())
        
        reply = QMessageBox.question(
            self, "确认", "确定要删除选中的备份吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self.backup_manager.delete_backup(backup_id)
            
            if success:
                QMessageBox.information(self, "成功", "备份已删除")
                self._load_backup_list()
            else:
                QMessageBox.warning(self, "失败", "删除备份失败")
    
    def _clean_synced_data(self):
        """清理已同步数据"""
        days = self.synced_days.value()
        
        reply = QMessageBox.question(
            self, "确认", 
            f"确定要清理 {days} 天前的已同步数据吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = self.cleaner.clean_synced_data(self.user_id, days)
            
            message = f"""清理完成:
- 删除会话: {result['deleted_sessions']} 条
- 删除事件: {result['deleted_events']} 条
- 删除专注度记录: {result['deleted_focus']} 条"""
            
            QMessageBox.information(self, "完成", message)
            self._update_storage_info()
    
    def _clean_old_data(self):
        """清理旧数据"""
        days = self.old_days.value()
        
        reply = QMessageBox.warning(
            self, "警告", 
            f"确定要清理 {days} 天前的所有数据吗？\n这将包括未同步的数据！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = self.cleaner.clean_old_data(self.user_id, days)
            
            message = f"""清理完成:
- 删除会话: {result['deleted_sessions']} 条
- 删除事件: {result['deleted_events']} 条
- 删除专注度记录: {result['deleted_focus']} 条"""
            
            QMessageBox.information(self, "完成", message)
            self._update_storage_info()
    
    def _clean_incomplete_sessions(self):
        """清理未完成会话"""
        reply = QMessageBox.question(
            self, "确认", "确定要清理未完成的会话吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            count = self.cleaner.clean_incomplete_sessions(self.user_id)
            QMessageBox.information(self, "完成", f"已清理 {count} 个未完成会话")
            self._update_storage_info()
    
    def _vacuum_database(self):
        """优化数据库"""
        reply = QMessageBox.question(
            self, "确认", "确定要优化数据库吗？\n这可能需要一些时间。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self.cleaner.vacuum_database()
            
            if success:
                QMessageBox.information(self, "完成", "数据库优化完成")
                self._update_storage_info()
            else:
                QMessageBox.warning(self, "失败", "数据库优化失败")
    
    def _clear_all_data(self):
        """清空所有数据"""
        reply = QMessageBox.critical(
            self, "危险操作", 
            "⚠️ 警告：此操作将永久删除您的所有数据！\n\n确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 二次确认
            reply2 = QMessageBox.critical(
                self, "最后确认", 
                "这是最后一次确认！\n\n真的要删除所有数据吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply2 == QMessageBox.StandardButton.Yes:
                success = self.cleaner.clean_all_user_data(self.user_id)
                
                if success:
                    QMessageBox.information(self, "完成", "所有数据已清空")
                    self._update_storage_info()
                else:
                    QMessageBox.warning(self, "失败", "清空数据失败")
    
    def _update_storage_info(self):
        """更新存储信息"""
        info = self.cleaner.get_storage_info(self.user_id)
        
        text = f"""
数据库大小: {info['db_size_mb']:.2f} MB

学习会话:
  - 总数: {info['sessions']['total']} 条
  - 已同步: {info['sessions']['synced']} 条
  - 未同步: {info['sessions']['unsynced']} 条

行为事件: {info['event_count']} 条
专注度记录: {info['focus_count']} 条

数据日期范围:
  - 最早: {info['earliest_date'] or '无'}
  - 最新: {info['latest_date'] or '无'}
        """.strip()
        
        self.storage_info_label.setText(text)

