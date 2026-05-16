"""
数据导出模块
支持导出学习数据到CSV和Excel格式
"""

import csv
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import json

from data.local_db import DatabaseManager


class DataExporter:
    """数据导出器"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """
        初始化数据导出器
        
        Args:
            db_manager: 数据库管理器实例
        """
        self.db = db_manager or DatabaseManager()
    
    def export_sessions_to_csv(self, user_id: int, start_date: str, 
                               end_date: str, output_path: str) -> bool:
        """
        导出学习会话到CSV
        
        Args:
            user_id: 用户ID
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            output_path: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            # 查询会话数据
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT 
                    id, local_session_id, server_session_id,
                    start_time, end_time, duration, focus_score, status
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                ORDER BY start_time DESC
            """, (user_id, start_date, end_date))
            
            sessions = cursor.fetchall()
            
            if not sessions:
                print("没有找到符合条件的会话数据")
                return False
            
            # 写入CSV
            with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                # 写入表头
                writer.writerow([
                    '会话ID', '本地会话ID', '服务器会话ID',
                    '开始时间', '结束时间', '时长(秒)', '专注度', '状态'
                ])
                
                # 写入数据
                for session in sessions:
                    writer.writerow([
                        session['id'],
                        session['local_session_id'],
                        session['server_session_id'] or '',
                        session['start_time'],
                        session['end_time'] or '',
                        session['duration'] or 0,
                        f"{session['focus_score']:.2f}" if session['focus_score'] else '',
                        session['status']
                    ])
            
            print(f"✓ 成功导出 {len(sessions)} 条会话记录到: {output_path}")
            return True
            
        except Exception as e:
            print(f"✗ 导出CSV失败: {e}")
            return False
    
    def export_to_excel(self, user_id: int, start_date: str, 
                       end_date: str, output_path: str) -> bool:
        """
        导出完整数据到Excel（多个工作表）
        
        Args:
            user_id: 用户ID
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            output_path: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 1. 查询会话数据
            cursor.execute("""
                SELECT 
                    id, local_session_id, start_time, end_time,
                    duration, focus_score, status
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                ORDER BY start_time DESC
            """, (user_id, start_date, end_date))
            sessions = [dict(row) for row in cursor.fetchall()]
            
            # 2. 查询事件数据
            cursor.execute("""
                SELECT 
                    be.id, be.session_id, be.event_type, be.severity,
                    be.duration, be.timestamp, be.metadata
                FROM behavior_events be
                JOIN study_sessions ss ON be.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(be.timestamp) BETWEEN ? AND ?
                ORDER BY be.timestamp DESC
            """, (user_id, start_date, end_date))
            events = [dict(row) for row in cursor.fetchall()]
            
            # 3. 查询专注度记录
            cursor.execute("""
                SELECT 
                    fr.id, fr.session_id, fr.focus_score, fr.timestamp
                FROM focus_records fr
                JOIN study_sessions ss ON fr.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(fr.timestamp) BETWEEN ? AND ?
                ORDER BY fr.timestamp DESC
            """, (user_id, start_date, end_date))
            focus_records = [dict(row) for row in cursor.fetchall()]
            
            if not sessions:
                print("没有找到符合条件的数据")
                return False
            
            # 创建Excel写入器
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # 工作表1: 学习会话
                df_sessions = pd.DataFrame(sessions)
                df_sessions.columns = ['ID', '本地会话ID', '开始时间', '结束时间', 
                                      '时长(秒)', '专注度', '状态']
                df_sessions.to_excel(writer, sheet_name='学习会话', index=False)
                
                # 工作表2: 行为事件
                if events:
                    df_events = pd.DataFrame(events)
                    df_events.columns = ['ID', '会话ID', '事件类型', '严重程度',
                                        '持续时长', '时间戳', '元数据']
                    df_events.to_excel(writer, sheet_name='行为事件', index=False)
                
                # 工作表3: 专注度记录
                if focus_records:
                    df_focus = pd.DataFrame(focus_records)
                    df_focus.columns = ['ID', '会话ID', '专注度', '时间戳']
                    df_focus.to_excel(writer, sheet_name='专注度记录', index=False)
            
            print(f"✓ 成功导出数据到Excel: {output_path}")
            print(f"  - 会话记录: {len(sessions)} 条")
            print(f"  - 行为事件: {len(events)} 条")
            print(f"  - 专注度记录: {len(focus_records)} 条")
            return True
            
        except Exception as e:
            print(f"✗ 导出Excel失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def export_statistics(self, user_id: int, start_date: str,
                         end_date: str, output_path: str) -> bool:
        """
        导出统计数据到CSV
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
            output_path: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 按日期统计
            cursor.execute("""
                SELECT 
                    DATE(start_time) as date,
                    COUNT(*) as session_count,
                    SUM(duration) as total_duration,
                    AVG(focus_score) as avg_focus,
                    MIN(focus_score) as min_focus,
                    MAX(focus_score) as max_focus
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                AND status = 'completed'
                GROUP BY DATE(start_time)
                ORDER BY date DESC
            """, (user_id, start_date, end_date))
            
            stats = cursor.fetchall()
            
            if not stats:
                print("没有找到统计数据")
                return False
            
            # 写入CSV
            with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                # 写入表头
                writer.writerow([
                    '日期', '会话数', '总时长(秒)', '平均专注度', 
                    '最低专注度', '最高专注度'
                ])
                
                # 写入数据
                for row in stats:
                    writer.writerow([
                        row['date'],
                        row['session_count'],
                        row['total_duration'] or 0,
                        f"{row['avg_focus']:.2f}" if row['avg_focus'] else '',
                        f"{row['min_focus']:.2f}" if row['min_focus'] else '',
                        f"{row['max_focus']:.2f}" if row['max_focus'] else ''
                    ])
            
            print(f"✓ 成功导出统计数据到: {output_path}")
            return True
            
        except Exception as e:
            print(f"✗ 导出统计数据失败: {e}")
            return False
    
    def get_export_summary(self, user_id: int, start_date: str, 
                          end_date: str) -> Dict[str, Any]:
        """
        获取导出数据摘要
        
        Args:
            user_id: 用户ID
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            数据摘要字典
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 统计会话数
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
            """, (user_id, start_date, end_date))
            session_count = cursor.fetchone()['count']
            
            # 统计事件数
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM behavior_events be
                JOIN study_sessions ss ON be.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(be.timestamp) BETWEEN ? AND ?
            """, (user_id, start_date, end_date))
            event_count = cursor.fetchone()['count']
            
            # 统计专注度记录数
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM focus_records fr
                JOIN study_sessions ss ON fr.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(fr.timestamp) BETWEEN ? AND ?
            """, (user_id, start_date, end_date))
            focus_count = cursor.fetchone()['count']
            
            return {
                'session_count': session_count,
                'event_count': event_count,
                'focus_count': focus_count,
                'start_date': start_date,
                'end_date': end_date
            }
            
        except Exception as e:
            print(f"✗ 获取导出摘要失败: {e}")
            return {
                'session_count': 0,
                'event_count': 0,
                'focus_count': 0,
                'start_date': start_date,
                'end_date': end_date
            }

