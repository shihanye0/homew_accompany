"""
诊断图表问题 - 系统性排查
"""
import sys
import os
sys.path.insert(0, 'src')

print("=" * 80)
print("图表问题诊断报告")
print("=" * 80)

# 1. 检查matplotlib配置
print("\n【1. Matplotlib配置检查】")
import matplotlib
print(f"  后端: {matplotlib.get_backend()}")
import matplotlib.pyplot as plt
print(f"  字体family: {plt.rcParams['font.family']}")
print(f"  字体sans-serif: {plt.rcParams['font.sans-serif'][:3]}")
print(f"  unicode_minus: {plt.rcParams['axes.unicode_minus']}")

# 2. 检查可用中文字体
print("\n【2. 系统中文字体检查】")
import matplotlib.font_manager as fm
chinese_fonts = []
for font in fm.fontManager.ttflist:
    if 'YaHei' in font.name or 'SimHei' in font.name or 'SimSun' in font.name:
        chinese_fonts.append(font.name)
chinese_fonts = list(set(chinese_fonts))
print(f"  找到 {len(chinese_fonts)} 个中文字体:")
for font in chinese_fonts:
    print(f"    - {font}")

# 3. 检查ChartGenerator初始化
print("\n【3. ChartGenerator初始化检查】")
try:
    from analysis.chart_generator import ChartGenerator
    generator = ChartGenerator()
    print("  ✓ ChartGenerator初始化成功")
    print(f"  ✓ 输出目录: {generator.output_dir}")
except Exception as e:
    print(f"  ✗ 初始化失败: {e}")

# 4. 检查所有图表生成方法
print("\n【4. 图表生成方法检查】")
methods = [
    'generate_focus_trend_chart',
    'generate_duration_bar_chart',
    'generate_posture_pie_chart',
    'generate_time_heatmap',
    'generate_radar_chart',
    'generate_combined_chart'
]
for method in methods:
    if hasattr(generator, method):
        print(f"  ✓ {method} 存在")
    else:
        print(f"  ✗ {method} 不存在")

# 5. 测试单个图表生成（专注度趋势）
print("\n【5. 测试专注度趋势图生成】")
from datetime import datetime, timedelta
test_data = []
for i in range(7):
    date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
    test_data.append({
        'date': date,
        'avg_focus_score': 60 + i * 5
    })

try:
    chart_path = generator.generate_focus_trend_chart(test_data, "测试专注度趋势")
    print(f"  ✓ 图表生成成功: {chart_path}")
    print(f"  ✓ 文件大小: {os.path.getsize(chart_path)/1024:.1f} KB")
    
    # 检查图表内容
    from PIL import Image
    img = Image.open(chart_path)
    print(f"  ✓ 图片尺寸: {img.size}")
    
except Exception as e:
    print(f"  ✗ 生成失败: {e}")
    import traceback
    traceback.print_exc()

# 6. 测试组合图表生成
print("\n【6. 测试组合图表生成】")
duration_data = []
for i in range(7):
    date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
    duration_data.append({
        'date': date,
        'total_duration': 7200 + i * 1800
    })

try:
    chart_path = generator.generate_combined_chart(test_data, duration_data, "测试组合图表")
    print(f"  ✓ 图表生成成功: {chart_path}")
    print(f"  ✓ 文件大小: {os.path.getsize(chart_path)/1024:.1f} KB")
    
    from PIL import Image
    img = Image.open(chart_path)
    print(f"  ✓ 图片尺寸: {img.size}")
    
    # 打开查看
    import subprocess
    subprocess.Popen(['start', chart_path], shell=True)
    print(f"  ✓ 已打开图表查看")
    
except Exception as e:
    print(f"  ✗ 生成失败: {e}")
    import traceback
    traceback.print_exc()

# 7. 检查StatisticsWindow调用
print("\n【7. StatisticsWindow图表调用检查】")
print("  统计窗口使用的图表生成方法:")
print("    - generate_focus_trend_chart (每日/每周)")
print("    - generate_time_heatmap (每日)")
print("    - generate_radar_chart (每月)")
print("  ⚠ 注意: 统计窗口没有使用 generate_combined_chart")

# 8. 问题总结
print("\n" + "=" * 80)
print("【问题总结】")
print("=" * 80)
print("\n可能的问题原因:")
print("  1. 统计窗口使用单独的图表方法，而不是combined_chart")
print("  2. 每个图表方法可能有自己的字体配置问题")
print("  3. PyQt6显示图表时可能重新初始化matplotlib")
print("  4. 图表在嵌入QLabel时可能被缩放，导致比例问题")
print("\n建议的修复方案:")
print("  1. 修复所有单独的图表生成方法的字体配置")
print("  2. 在每个方法开始时强制设置中文字体")
print("  3. 统一图表尺寸和布局参数")
print("  4. 修改统计窗口使用combined_chart而不是单独方法")
print("=" * 80)

input("\n按回车键退出...")
