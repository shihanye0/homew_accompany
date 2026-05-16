"""
报告生成器模块
"""

import sys
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from io import BytesIO
import json
import asyncio

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.paths import get_data_dir
from utils.async_calculator import ReportAsyncGenerator


class ReportGenerator:
    """报告生成器类"""
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        初始化报告生成器
        
        Args:
            output_dir: 报告输出目录，默认为项目数据目录下的reports文件夹
        """
        if output_dir is None:
            output_dir = os.path.join(get_data_dir(), 'reports')
        
        self.output_dir = output_dir
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 初始化异步生成器
        self.async_generator = ReportAsyncGenerator(max_workers=2)
    
    def generate_daily_report(self, user_info: Dict[str, Any], 
                             stats: Dict[str, Any],
                             charts: Dict[str, str]) -> str:
        """
        生成每日学习报告
        
        Args:
            user_info: 用户信息 {'username': str, 'real_name': str}
            stats: 统计数据
            charts: 图表文件路径字典 {'focus_trend': path, 'time_dist': path, ...}
            
        Returns:
            报告文件路径
        """
        date = stats.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # 组装报告数据
        report_data = {
            'title': f'{date} 每日学习报告',
            'user_info': user_info,
            'date': date,
            'stats': stats,
            'charts': charts,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 生成HTML报告
        html_path = self._generate_html_report(report_data, 'daily')
        
        return html_path
    
    def generate_weekly_report(self, user_info: Dict[str, Any],
                              stats: Dict[str, Any],
                              daily_stats: List[Dict[str, Any]],
                              charts: Dict[str, str]) -> str:
        """
        生成每周学习报告
        
        Args:
            user_info: 用户信息
            stats: 周统计数据
            daily_stats: 每日统计数据列表
            charts: 图表文件路径字典
            
        Returns:
            报告文件路径
        """
        year = stats.get('year')
        week = stats.get('week')
        
        # 组装报告数据
        report_data = {
            'title': f'{year}年第{week}周 学习报告',
            'user_info': user_info,
            'year': year,
            'week': week,
            'start_date': stats.get('start_date'),
            'end_date': stats.get('end_date'),
            'stats': stats,
            'daily_stats': daily_stats,
            'charts': charts,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 生成HTML报告
        html_path = self._generate_html_report(report_data, 'weekly')
        
        return html_path
    
    def generate_monthly_report(self, user_info: Dict[str, Any],
                               stats: Dict[str, Any],
                               weekly_stats: List[Dict[str, Any]],
                               charts: Dict[str, str]) -> str:
        """
        生成每月学习报告
        
        Args:
            user_info: 用户信息
            stats: 月统计数据
            weekly_stats: 每周统计数据列表
            charts: 图表文件路径字典
            
        Returns:
            报告文件路径
        """
        year = stats.get('year')
        month = stats.get('month')
        
        # 组装报告数据
        report_data = {
            'title': f'{year}年{month}月 学习报告',
            'user_info': user_info,
            'year': year,
            'month': month,
            'start_date': stats.get('start_date'),
            'end_date': stats.get('end_date'),
            'stats': stats,
            'weekly_stats': weekly_stats,
            'charts': charts,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 生成HTML报告
        html_path = self._generate_html_report(report_data, 'monthly')
        
        return html_path
    
    def _generate_html_report(self, data: Dict[str, Any], report_type: str) -> str:
        """
        生成HTML格式报告
        
        Args:
            data: 报告数据
            report_type: 报告类型 (daily/weekly/monthly)
            
        Returns:
            HTML文件路径
        """
        # 生成HTML内容
        html_content = self._build_html_content(data, report_type)
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{report_type}_report_{timestamp}.html"
        filepath = os.path.join(self.output_dir, filename)
        
        # 保存文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filepath
    
    def _build_html_content(self, data: Dict[str, Any], report_type: str) -> str:
        """
        构建HTML内容
        
        Args:
            data: 报告数据
            report_type: 报告类型
            
        Returns:
            HTML字符串
        """
        stats = data['stats']
        user_info = data['user_info']
        
        # 格式化时长
        total_duration = stats.get('total_duration', 0)
        hours = total_duration // 3600
        minutes = (total_duration % 3600) // 60
        duration_str = f"{hours}小时{minutes}分钟"
        
        # 格式化专注度
        avg_focus = stats.get('avg_focus_score', 0)
        focus_str = f"{avg_focus:.1f}%"
        
        # 效率评级
        efficiency_score = stats.get('efficiency_score', 0)
        if efficiency_score >= 80:
            efficiency_level = "优秀"
            efficiency_color = "#4CAF50"
        elif efficiency_score >= 60:
            efficiency_level = "良好"
            efficiency_color = "#2196F3"
        elif efficiency_score >= 40:
            efficiency_level = "一般"
            efficiency_color = "#FF9800"
        else:
            efficiency_level = "需改进"
            efficiency_color = "#F44336"
        
        # 健康评级
        health_score = stats.get('health_score', 0)
        if health_score >= 80:
            health_level = "健康"
            health_color = "#4CAF50"
        elif health_score >= 60:
            health_level = "良好"
            health_color = "#2196F3"
        else:
            health_level = "需注意"
            health_color = "#FF9800"
        
        # 构建HTML
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{data['title']}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Microsoft YaHei', 'SimHei', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 32px;
            margin-bottom: 10px;
        }}
        
        .header .subtitle {{
            font-size: 16px;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section-title {{
            font-size: 24px;
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            transition: transform 0.3s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        
        .stat-label {{
            font-size: 14px;
            color: #666;
            margin-bottom: 10px;
        }}
        
        .stat-value {{
            font-size: 28px;
            font-weight: bold;
            color: #333;
        }}
        
        .stat-unit {{
            font-size: 14px;
            color: #999;
            margin-left: 5px;
        }}
        
        .chart-container {{
            margin: 20px 0;
            text-align: center;
        }}
        
        .chart-container img {{
            max-width: 100%;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        
        .analysis {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }}
        
        .analysis h3 {{
            color: #667eea;
            margin-bottom: 15px;
        }}
        
        .analysis ul {{
            list-style: none;
            padding-left: 0;
        }}
        
        .analysis li {{
            padding: 10px 0;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .analysis li:last-child {{
            border-bottom: none;
        }}
        
        .analysis li::before {{
            content: "✓ ";
            color: #4CAF50;
            font-weight: bold;
            margin-right: 10px;
        }}
        
        .suggestions {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        
        .suggestions h3 {{
            color: #856404;
            margin-bottom: 15px;
        }}
        
        .suggestions ul {{
            list-style: none;
            padding-left: 0;
        }}
        
        .suggestions li {{
            padding: 8px 0;
            color: #856404;
        }}
        
        .suggestions li::before {{
            content: "💡 ";
            margin-right: 10px;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        
        .badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: bold;
            color: white;
        }}
        
        .table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        
        .table th {{
            background: #667eea;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        
        .table td {{
            padding: 12px;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .table tr:hover {{
            background: #f8f9fa;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{data['title']}</h1>
            <div class="subtitle">
                学生: {user_info.get('real_name', user_info.get('username', '未知'))} | 
                生成时间: {data['generated_at']}
            </div>
        </div>
        
        <div class="content">
            <!-- 学习概况 -->
            <div class="section">
                <h2 class="section-title">📊 学习概况</h2>
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-label">学习时长</div>
                        <div class="stat-value">{duration_str}</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">平均专注度</div>
                        <div class="stat-value">{focus_str}</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">学习效率</div>
                        <div class="stat-value">
                            <span class="badge" style="background-color: {efficiency_color}">
                                {efficiency_level}
                            </span>
                        </div>
                        <div style="font-size: 14px; color: #666; margin-top: 5px;">
                            {efficiency_score:.1f}分
                        </div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-label">健康状况</div>
                        <div class="stat-value">
                            <span class="badge" style="background-color: {health_color}">
                                {health_level}
                            </span>
                        </div>
                        <div style="font-size: 14px; color: #666; margin-top: 5px;">
                            {health_score:.1f}分
                        </div>
                    </div>
                </div>
            </div>
"""
        
        # 添加图表
        charts = data.get('charts', {})
        if charts:
            html += """
            <!-- 数据可视化 -->
            <div class="section">
                <h2 class="section-title">📈 数据可视化</h2>
"""
            for chart_name, chart_path in charts.items():
                if chart_path and os.path.exists(chart_path):
                    # 将图片转换为base64嵌入HTML
                    import base64
                    with open(chart_path, 'rb') as f:
                        img_data = base64.b64encode(f.read()).decode()
                    html += f"""
                <div class="chart-container">
                    <img src="data:image/png;base64,{img_data}" alt="{chart_name}">
                </div>
"""
            html += """
            </div>
"""
        
        # 添加学习习惯分析
        html += f"""
            <!-- 学习习惯分析 -->
            <div class="section">
                <h2 class="section-title">🎯 学习习惯分析</h2>
                <div class="analysis">
                    <h3>优点</h3>
                    <ul>
"""
        
        # 根据数据生成分析
        if avg_focus >= 70:
            html += "                        <li>专注度表现优秀，能够保持良好的学习状态</li>\n"
        
        if total_duration >= 7200:  # 2小时
            html += "                        <li>学习时长充足，达到了每日学习目标</li>\n"
        
        if stats.get('posture_alerts', 0) <= 5:
            html += "                        <li>姿态保持良好，较少出现不良坐姿</li>\n"
        
        html += """
                    </ul>
                </div>
"""
        
        # 添加改进建议
        html += """
                <div class="suggestions">
                    <h3>💡 改进建议</h3>
                    <ul>
"""
        
        # 根据数据生成建议
        if avg_focus < 70:
            html += "                        <li>专注度有待提高，建议减少学习环境中的干扰因素</li>\n"
        
        if total_duration < 7200:
            html += "                        <li>学习时长略显不足，建议每天保持至少2小时的学习时间</li>\n"
        
        if stats.get('posture_alerts', 0) > 5:
            html += "                        <li>注意保持正确坐姿，避免长时间低头或趴桌</li>\n"
        
        html += """
                        <li>建议每45分钟休息10分钟，保护视力和身体健康</li>
                        <li>保持规律的学习时间，养成良好的学习习惯</li>
                    </ul>
                </div>
            </div>
"""
        
        # 添加详细数据（如果是周报或月报）
        if report_type == 'weekly' and 'daily_stats' in data:
            html += """
            <!-- 每日详情 -->
            <div class="section">
                <h2 class="section-title">📅 每日详情</h2>
                <table class="table">
                    <thead>
                        <tr>
                            <th>日期</th>
                            <th>学习时长</th>
                            <th>专注度</th>
                            <th>效率得分</th>
                        </tr>
                    </thead>
                    <tbody>
"""
            for daily in data['daily_stats']:
                daily_duration = daily.get('total_duration', 0)
                daily_hours = daily_duration // 3600
                daily_minutes = (daily_duration % 3600) // 60
                html += f"""
                        <tr>
                            <td>{daily.get('date', '-')}</td>
                            <td>{daily_hours}小时{daily_minutes}分钟</td>
                            <td>{daily.get('avg_focus_score', 0):.1f}%</td>
                            <td>{daily.get('efficiency_score', 0):.1f}分</td>
                        </tr>
"""
            html += """
                    </tbody>
                </table>
            </div>
"""
        
        # 结束HTML
        html += """
        </div>
        
        <div class="footer">
            <p>本报告由作业陪伴系统自动生成</p>
            <p>© 2026 Homework Companion System</p>
        </div>
    </div>
</body>
</html>
"""
        
        return html
    
    def generate_pdf_report(self, html_path: str) -> str:
        """
        将HTML报告转换为PDF格式
        
        Args:
            html_path: HTML文件路径
            
        Returns:
            PDF文件路径
        """
        # TODO: 实现PDF转换
        # 可以使用 weasyprint 或 pdfkit 库
        # 这里先返回HTML路径
        return html_path
    
    def save_report_metadata(self, report_path: str, metadata: Dict[str, Any]) -> str:
        """
        保存报告元数据
        
        Args:
            report_path: 报告文件路径
            metadata: 元数据
            
        Returns:
            元数据文件路径
        """
        metadata_path = report_path.replace('.html', '_metadata.json')
        
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        return metadata_path
    
    async def generate_daily_report_async(self, user_info: Dict[str, Any], 
                                         stats: Dict[str, Any],
                                         charts: Dict[str, str]) -> str:
        """
        异步生成每日学习报告
        
        Args:
            user_info: 用户信息 {'username': str, 'real_name': str}
            stats: 统计数据
            charts: 图表文件路径字典 {'focus_trend': path, 'time_dist': path, ...}
            
        Returns:
            报告文件路径
        """
        date = stats.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # 组装报告数据
        report_data = {
            'title': f'{date} 每日学习报告',
            'user_info': user_info,
            'date': date,
            'stats': stats,
            'charts': charts,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 异步生成HTML报告(在线程池中执行)
        loop = asyncio.get_event_loop()
        html_path = await loop.run_in_executor(
            None,
            self._generate_html_report,
            report_data,
            'daily'
        )
        
        return html_path
    
    def close(self):
        """关闭报告生成器,释放资源"""
        if hasattr(self, 'async_generator'):
            self.async_generator.shutdown()
