"""
最终测试 - 验证所有修复
"""
import sys
import os
sys.path.insert(0, 'src')

from analysis.chart_generator import ChartGenerator
from datetime import datetime, timedelta

print("=" * 80)
print("最终测试 - 验证所有修复")
print("=" * 80)

generator = ChartGenerator()

# 准备测试数据
focus_data = []
duration_data = []
for i in range(7):
    date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
    focus_data.append({
        'date': date,
        'avg_focus_score': 60 + i * 5
    })
    duration_data.append({
        'date': date,
        'total_duration': 7200 + i * 1800
    })

print("\n【测试1: 专注度趋势图】")
try:
    path = generator.generate_focus_trend_chart(focus_data, "测试专注度趋势")
    print(f"✓ 生成成功: {os.path.basename(path)}")
    print(f"  文件大小: {os.path.getsize(path)/1024:.1f} KB")
except Exception as e:
    print(f"✗ 失败: {e}")

print("\n【测试2: 学习时长柱状图】")
try:
    path = generator.generate_duration_bar_chart(duration_data, "测试学习时长")
    print(f"✓ 生成成功: {os.path.basename(path)}")
    print(f"  文件大小: {os.path.getsize(path)/1024:.1f} KB")
except Exception as e:
    print(f"✗ 失败: {e}")

print("\n【测试3: 组合图表】")
try:
    path = generator.generate_combined_chart(focus_data, duration_data, "测试组合图表")
    print(f"✓ 生成成功: {os.path.basename(path)}")
    print(f"  文件大小: {os.path.getsize(path)/1024:.1f} KB")
    
    # 打开查看
    import subprocess
    subprocess.Popen(['start', path], shell=True)
    print(f"✓ 已打开图表查看")
except Exception as e:
    print(f"✗ 失败: {e}")

print("\n【测试4: 雷达图】")
try:
    radar_data = {
        '专注度': 75,
        '学习时长': 80,
        '姿态质量': 70,
        '持续性': 85,
        '健康状况': 78
    }
    path = generator.generate_radar_chart(radar_data, "测试雷达图")
    print(f"✓ 生成成功: {os.path.basename(path)}")
    print(f"  文件大小: {os.path.getsize(path)/1024:.1f} KB")
except Exception as e:
    print(f"✗ 失败: {e}")

print("\n" + "=" * 80)
print("测试完成！")
print("=" * 80)
print("\n请检查打开的图表:")
print("  1. 中文文字是否正常显示（不是方框）")
print("  2. 组合图表的两个子图是否高度相等")
print("  3. 图表是否清晰美观")
print("\n如果所有测试通过，说明修复成功！")
print("=" * 80)

input("\n按回车键退出...")
