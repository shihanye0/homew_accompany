"""
综合图表诊断 - 检查所有可能的问题
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from datetime import datetime, timedelta

from analysis.chart_generator import ChartGenerator

print("=" * 80)
print("综合图表诊断")
print("=" * 80)

# 1. 检查字体配置
print("\n【步骤1: 检查字体配置】")
print(f"当前字体列表: {plt.rcParams['font.sans-serif'][:5]}")
print(f"Unicode minus: {plt.rcParams['axes.unicode_minus']}")

# 查找中文字体
chinese_fonts = []
for font in fm.fontManager.ttflist:
    if 'YaHei' in font.name or 'SimHei' in font.name or 'SimSun' in font.name:
        chinese_fonts.append(font.name)
chinese_fonts = list(set(chinese_fonts))
print(f"系统中文字体: {chinese_fonts}")

# 2. 创建测试数据
print("\n【步骤2: 准备测试数据】")

# 专注度趋势数据（7天）
focus_data = []
for i in range(7):
    date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
    focus_data.append({
        'date': date,
        'avg_focus_score': 60 + i * 5
    })
print(f"✓ 专注度数据: {len(focus_data)} 天")

# 学习时长数据
duration_data = []
for i in range(7):
    date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
    duration_data.append({
        'date': date,
        'total_duration': 3600 * (2 + i * 0.5)
    })
print(f"✓ 时长数据: {len(duration_data)} 天")

# 时间分布数据（24小时）
time_dist = []
for hour in range(24):
    if 8 <= hour <= 22:  # 只在8-22点有数据
        time_dist.append({
            'hour': hour,
            'total_duration': 1800 if 14 <= hour <= 20 else 900
        })
print(f"✓ 时间分布数据: {len(time_dist)} 小时")

# 姿态数据
posture_data = {
    '正常': 150,
    '低头': 30,
    '趴桌': 10,
    '离开': 5
}
print(f"✓ 姿态数据: {len(posture_data)} 类型")

# 雷达图数据
radar_data = {
    '专注度': 75,
    '学习时长': 80,
    '姿态质量': 85,
    '持续性': 70,
    '健康状况': 78
}
print(f"✓ 雷达图数据: {len(radar_data)} 维度")

# 3. 测试所有图表方法
print("\n【步骤3: 测试所有图表方法】")
generator = ChartGenerator()

test_results = {}

# 测试1: 专注度趋势图
try:
    print("\n测试1: generate_focus_trend_chart")
    path = generator.generate_focus_trend_chart(focus_data, "专注度趋势测试")
    size = os.path.getsize(path) / 1024
    print(f"  ✓ 成功: {os.path.basename(path)} ({size:.1f} KB)")
    test_results['focus_trend'] = {'status': 'success', 'path': path}
except Exception as e:
    print(f"  ✗ 失败: {e}")
    test_results['focus_trend'] = {'status': 'failed', 'error': str(e)}

# 测试2: 学习时长柱状图
try:
    print("\n测试2: generate_duration_bar_chart")
    path = generator.generate_duration_bar_chart(duration_data, "学习时长测试")
    size = os.path.getsize(path) / 1024
    print(f"  ✓ 成功: {os.path.basename(path)} ({size:.1f} KB)")
    test_results['duration_bar'] = {'status': 'success', 'path': path}
except Exception as e:
    print(f"  ✗ 失败: {e}")
    test_results['duration_bar'] = {'status': 'failed', 'error': str(e)}

# 测试3: 姿态饼图
try:
    print("\n测试3: generate_posture_pie_chart")
    path = generator.generate_posture_pie_chart(posture_data, "姿态分布测试")
    size = os.path.getsize(path) / 1024
    print(f"  ✓ 成功: {os.path.basename(path)} ({size:.1f} KB)")
    test_results['posture_pie'] = {'status': 'success', 'path': path}
except Exception as e:
    print(f"  ✗ 失败: {e}")
    test_results['posture_pie'] = {'status': 'failed', 'error': str(e)}

# 测试4: 时间热力图
try:
    print("\n测试4: generate_time_heatmap")
    path = generator.generate_time_heatmap(time_dist, "学习时间热力图测试")
    size = os.path.getsize(path) / 1024
    print(f"  ✓ 成功: {os.path.basename(path)} ({size:.1f} KB)")
    test_results['time_heatmap'] = {'status': 'success', 'path': path}
except Exception as e:
    print(f"  ✗ 失败: {e}")
    test_results['time_heatmap'] = {'status': 'failed', 'error': str(e)}

# 测试5: 雷达图
try:
    print("\n测试5: generate_radar_chart")
    path = generator.generate_radar_chart(radar_data, "学习质量评估测试")
    size = os.path.getsize(path) / 1024
    print(f"  ✓ 成功: {os.path.basename(path)} ({size:.1f} KB)")
    test_results['radar'] = {'status': 'success', 'path': path}
except Exception as e:
    print(f"  ✗ 失败: {e}")
    test_results['radar'] = {'status': 'failed', 'error': str(e)}

# 测试6: 组合图表
try:
    print("\n测试6: generate_combined_chart")
    path = generator.generate_combined_chart(focus_data, duration_data, "学习概况测试")
    size = os.path.getsize(path) / 1024
    print(f"  ✓ 成功: {os.path.basename(path)} ({size:.1f} KB)")
    test_results['combined'] = {'status': 'success', 'path': path}
except Exception as e:
    print(f"  ✗ 失败: {e}")
    test_results['combined'] = {'status': 'failed', 'error': str(e)}

# 4. 总结测试结果
print("\n" + "=" * 80)
print("测试结果总结")
print("=" * 80)

success_count = sum(1 for r in test_results.values() if r['status'] == 'success')
total_count = len(test_results)

print(f"\n成功: {success_count}/{total_count}")
print(f"失败: {total_count - success_count}/{total_count}")

if success_count == total_count:
    print("\n✓ 所有图表生成成功！")
    print("\n生成的图表文件:")
    for name, result in test_results.items():
        if result['status'] == 'success':
            print(f"  - {os.path.basename(result['path'])}")
    
    print("\n请手动检查以下内容:")
    print("  1. 所有中文文字是否正常显示（标题、坐标轴、图例）")
    print("  2. 组合图表的两个子图高度是否相等")
    print("  3. 时间热力图的标签是否被遮盖")
    print("  4. 图表整体布局是否美观")
else:
    print("\n✗ 部分图表生成失败")
    for name, result in test_results.items():
        if result['status'] == 'failed':
            print(f"  - {name}: {result['error']}")

# 5. 打开一个组合图表供检查
if 'combined' in test_results and test_results['combined']['status'] == 'success':
    print("\n正在打开组合图表供检查...")
    import webbrowser
    webbrowser.open(test_results['combined']['path'])

print("\n" + "=" * 80)
print("诊断完成")
print("=" * 80)
