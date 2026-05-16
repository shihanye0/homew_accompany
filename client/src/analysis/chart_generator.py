"""
图表生成器模块
"""

import sys
import os
from typing import List, Dict, Any, Optional
import matplotlib
matplotlib.use('Qt5Agg')  # 使用Qt后端
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.font_manager as fm
from datetime import datetime
import numpy as np

# 强制设置中文字体 - 查找系统中的中文字体文件
def find_chinese_font():
    """查找系统中可用的中文字体（排除ExtB等扩展字体）"""
    chinese_fonts = []
    priority_fonts = []  # 优先字体列表
    
    for font in fm.fontManager.ttflist:
        font_name = font.name
        # 排除ExtB等扩展字体（它们不包含常用汉字）
        if 'ExtB' in font_name or 'ExtA' in font_name:
            continue
        
        # 优先使用这些字体
        if 'Microsoft YaHei' in font_name or 'YaHei' == font_name:
            priority_fonts.insert(0, font_name)  # 最高优先级
        elif 'SimHei' in font_name:
            priority_fonts.append(font_name)
        elif 'SimSun' in font_name and 'SimSun-' not in font_name:  # 排除SimSun-ExtB
            chinese_fonts.append(font_name)
    
    # 合并优先字体和普通字体
    all_fonts = priority_fonts + chinese_fonts
    return list(dict.fromkeys(all_fonts))  # 去重并保持顺序

# 获取可用的中文字体
available_fonts = find_chinese_font()
if available_fonts:
    print(f"✓ 找到中文字体: {available_fonts}")
    # 使用找到的字体，优先使用Microsoft YaHei和SimHei
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
else:
    print("✗ 未找到中文字体，使用默认字体")
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun']

plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
plt.rcParams['font.size'] = 10  # 设置默认字体大小

# 验证字体配置
print(f"✓ Matplotlib字体配置: {plt.rcParams['font.sans-serif'][:3]}")


class ChartGenerator:
    """图表生成器类"""
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        初始化图表生成器
        
        Args:
            output_dir: 图表输出目录，默认为临时目录
        """
        if output_dir is None:
            import tempfile
            output_dir = tempfile.gettempdir()
        
        self.output_dir = output_dir
        
        # 设置默认样式
        plt.style.use('seaborn-v0_8-darkgrid')
    
    def generate_focus_trend_chart(self, data: List[Dict[str, Any]], 
                                   title: str = "专注度趋势") -> str:
        """
        生成专注度趋势折线图
        
        Args:
            data: 数据列表，每个元素包含 date 和 avg_focus_score
            title: 图表标题
            
        Returns:
            图表文件路径
        """
        if not data:
            raise ValueError("数据为空")
        
        # 强制设置中文字体（每个方法都需要）
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 提取数据
        dates = [datetime.strptime(item['date'], '%Y-%m-%d') for item in data]
        scores = [item['avg_focus_score'] for item in data]
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 绘制折线图
        ax.plot(dates, scores, marker='o', linewidth=2, markersize=8,
                color='#4CAF50', label='专注度')
        
        # 添加参考线
        ax.axhline(y=70, color='orange', linestyle='--', linewidth=1, 
                  alpha=0.7, label='良好线(70%)')
        ax.axhline(y=50, color='red', linestyle='--', linewidth=1, 
                  alpha=0.7, label='警戒线(50%)')
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('专注度 (%)', fontsize=12)
        
        # 格式化x轴日期
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator())
        # 使用更小的旋转角度和右对齐，避免底部黑条
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha='right', fontsize=11)
        
        # 设置y轴范围
        ax.set_ylim(0, 100)
        
        # 添加网格
        ax.grid(True, alpha=0.3)
        
        # 添加图例
        ax.legend(loc='best')
        
        # 调整布局 - 增加底部边距确保标签可见
        plt.tight_layout()
        plt.subplots_adjust(bottom=0.15)  # 增加底部边距
        
        # 保存图表 - 使用pad_inches确保标签不被裁剪
        filename = f"focus_trend_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', pad_inches=0.2)
        plt.close()
        
        return filepath
    
    def generate_duration_bar_chart(self, data: List[Dict[str, Any]], 
                                    title: str = "学习时长统计") -> str:
        """
        生成学习时长柱状图
        
        Args:
            data: 数据列表，每个元素包含 date 和 total_duration
            title: 图表标题
            
        Returns:
            图表文件路径
        """
        if not data:
            raise ValueError("数据为空")
        
        # 强制设置中文字体
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 提取数据
        dates = [item['date'] for item in data]
        durations = [item['total_duration'] / 3600 for item in data]  # 转换为小时
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 绘制柱状图
        bars = ax.bar(dates, durations, color='#2196F3', alpha=0.8, width=0.6)
        
        # 在柱子上添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}h',
                   ha='center', va='bottom', fontsize=10)
        
        # 添加参考线（理想学习时长）
        ax.axhline(y=2, color='green', linestyle='--', linewidth=1, 
                  alpha=0.5, label='最低目标(2h)')
        ax.axhline(y=4, color='orange', linestyle='--', linewidth=1, 
                  alpha=0.5, label='理想目标(4h)')
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('学习时长 (小时)', fontsize=12)
        
        # 旋转x轴标签 - 使用更小角度和右对齐
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha='right', fontsize=11)
        
        # 添加网格
        ax.grid(True, alpha=0.3, axis='y')
        
        # 添加图例
        ax.legend(loc='best')
        
        # 调整布局 - 增加底部边距
        plt.tight_layout()
        plt.subplots_adjust(bottom=0.15)
        
        # 保存图表 - 增加padding避免标签被裁剪
        filename = f"duration_bar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', pad_inches=0.2)
        plt.close()
        
        return filepath
    
    def generate_posture_pie_chart(self, data: Dict[str, int], 
                                   title: str = "姿态分布") -> str:
        """
        生成姿态分布饼图
        
        Args:
            data: 姿态数据字典，键为姿态类型，值为次数
            title: 图表标题
            
        Returns:
            图表文件路径
        """
        if not data or sum(data.values()) == 0:
            raise ValueError("数据为空或全为0")
        
        # 强制设置中文字体
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 过滤掉值为0的项
        filtered_data = {k: v for k, v in data.items() if v > 0}
        
        # 提取数据
        labels = list(filtered_data.keys())
        sizes = list(filtered_data.values())
        
        # 定义颜色
        colors = ['#FF6B6B', '#FFA500', '#4ECDC4', '#95E1D3']
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # 绘制饼图
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors,
                                           autopct='%1.1f%%', startangle=90,
                                           textprops={'fontsize': 12})
        
        # 美化百分比文字
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)
        
        # 设置标题
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # 确保饼图是圆形
        ax.axis('equal')
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        filename = f"posture_pie_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def generate_time_heatmap(self, data: List[Dict[str, Any]], 
                             title: str = "学习时间热力图") -> str:
        """
        生成学习时间热力图
        
        Args:
            data: 数据列表，每个元素包含 hour 和 total_duration
            title: 图表标题
            
        Returns:
            图表文件路径
        """
        if not data:
            raise ValueError("数据为空")
        
        # 强制设置中文字体
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 创建24小时的数组
        hours = np.arange(24)
        durations = np.zeros(24)
        
        # 填充数据
        for item in data:
            hour = item['hour']
            duration = item['total_duration'] / 3600  # 转换为小时
            durations[hour] = duration
        
        # 创建图表 - 增加高度避免标签被遮盖
        fig, ax = plt.subplots(figsize=(14, 4))
        
        # 绘制热力图
        im = ax.imshow([durations], cmap='YlOrRd', aspect='auto', 
                      vmin=0, vmax=durations.max() if durations.max() > 0 else 1)
        
        # 设置x轴刻度 - 减少旋转角度
        ax.set_xticks(hours)
        ax.set_xticklabels([f'{h:02d}:00' for h in hours], rotation=30, ha='right', fontsize=9)
        
        # 隐藏y轴
        ax.set_yticks([])
        
        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax, orientation='horizontal', pad=0.15, shrink=0.8)
        cbar.set_label('学习时长 (小时)', fontsize=10)
        
        # 在每个格子上添加数值
        for i, duration in enumerate(durations):
            if duration > 0:
                text = ax.text(i, 0, f'{duration:.1f}',
                             ha="center", va="center", color="black", fontsize=8, fontweight='bold')
        
        # 设置标题
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        # 调整布局 - 增加底部边距
        plt.tight_layout(rect=[0, 0.05, 1, 1])
        
        # 保存图表
        filename = f"time_heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', pad_inches=0.3)
        plt.close()
        
        return filepath
    
    def generate_radar_chart(self, data: Dict[str, float], 
                            title: str = "学习质量评估") -> str:
        """
        生成多维度雷达图
        
        Args:
            data: 评估数据字典，键为维度名称，值为得分(0-100)
            title: 图表标题
            
        Returns:
            图表文件路径
        """
        if not data:
            raise ValueError("数据为空")
        
        # 强制设置中文字体
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 提取数据
        categories = list(data.keys())
        values = list(data.values())
        
        # 闭合雷达图
        categories = categories + [categories[0]]
        values = values + [values[0]]
        
        # 计算角度
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=True)
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))
        
        # 绘制雷达图
        ax.plot(angles, values, 'o-', linewidth=2, color='#4CAF50', label='当前水平')
        ax.fill(angles, values, alpha=0.25, color='#4CAF50')
        
        # 添加参考线（理想水平）
        ideal_values = [80] * len(categories)
        ax.plot(angles, ideal_values, '--', linewidth=1, color='orange', 
               alpha=0.7, label='理想水平(80分)')
        
        # 设置刻度标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories[:-1], fontsize=11)
        
        # 设置y轴范围
        ax.set_ylim(0, 100)
        ax.set_yticks([20, 40, 60, 80, 100])
        ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=9)
        
        # 添加网格
        ax.grid(True, alpha=0.3)
        
        # 设置标题
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # 添加图例
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        filename = f"radar_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def generate_combined_chart(self, focus_data: List[Dict], duration_data: List[Dict],
                               title: str = "学习概况") -> str:
        """
        生成组合图表（专注度+时长）
        
        Args:
            focus_data: 专注度数据
            duration_data: 时长数据
            title: 图表标题
            
        Returns:
            图表文件路径
        """
        if not focus_data or not duration_data:
            raise ValueError("数据为空")
        
        # 强制设置中文字体
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 提取数据
        if not focus_data or not duration_data:
            raise ValueError("数据为空")
        
        # 提取数据
        dates = [datetime.strptime(item['date'], '%Y-%m-%d') for item in focus_data]
        focus_scores = [item['avg_focus_score'] for item in focus_data]
        durations = [item['total_duration'] / 3600 for item in duration_data]
        
        # 创建图表 - 使用相同的高度比例
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), 
                                       gridspec_kw={'height_ratios': [1, 1]})
        
        # 上图：专注度趋势
        ax1.plot(dates, focus_scores, marker='o', linewidth=2, markersize=8,
                color='#4CAF50', label='专注度')
        ax1.axhline(y=70, color='orange', linestyle='--', linewidth=1, 
                   alpha=0.7, label='良好线(70%)')
        ax1.axhline(y=50, color='red', linestyle='--', linewidth=1, 
                   alpha=0.7, label='警戒线(50%)')
        ax1.set_ylabel('专注度 (%)', fontsize=12, fontweight='bold')
        ax1.set_ylim(0, 100)
        ax1.grid(True, alpha=0.3)
        ax1.legend(loc='best', fontsize=10)
        ax1.set_title('专注度趋势', fontsize=14, fontweight='bold', pad=10)
        
        # 下图：学习时长
        bars = ax2.bar(dates, durations, color='#2196F3', alpha=0.8, width=0.8)
        
        # 在柱子上添加数值标签
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}h',
                       ha='center', va='bottom', fontsize=9)
        
        ax2.axhline(y=2, color='green', linestyle='--', linewidth=1, 
                   alpha=0.7, label='最低目标(2h)')
        ax2.axhline(y=4, color='orange', linestyle='--', linewidth=1, 
                   alpha=0.7, label='理想目标(4h)')
        ax2.set_ylabel('学习时长 (小时)', fontsize=12, fontweight='bold')
        ax2.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        ax2.legend(loc='best', fontsize=10)
        ax2.set_title('学习时长统计', fontsize=14, fontweight='bold', pad=10)
        
        # 格式化x轴
        for ax in [ax1, ax2]:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
            ax.xaxis.set_major_locator(mdates.DayLocator())
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 设置总标题
        fig.suptitle(title, fontsize=16, fontweight='bold', y=0.995)
        
        # 调整布局 - 增加子图之间的间距
        plt.tight_layout(rect=[0, 0, 1, 0.99])
        plt.subplots_adjust(hspace=0.3)
        
        # 保存图表
        filename = f"combined_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        return filepath
