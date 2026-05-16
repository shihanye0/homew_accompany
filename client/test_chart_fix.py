"""
测试图表修复 - 中文字体和比例
"""
import sys
sys.path.insert(0, 'src')

from analysis.chart_generator import ChartGenerator
from datetime import datetime, timedelta
import os

def test_chart_generation():
    """测试图表生成"""
    
    print("=" * 60)
    print("测试图表生成 - 中文字体和比例修复")
    print("=" * 60)
    
    # 创建图表生成器
    generator = ChartGenerator()
    
    # 准备测试数据
    today = datetime.now()
    focus_data = []
    duration_data = []
    
    for i in range(7):
        date = (today - timedelta(days=6-i)).strftime('%Y-%m-%d')
        focus_data.append({
            'date': date,
            'avg_focus_score': 60 + i * 5
        })
        duration_data.append({
            'date': date,
            'total_duration': 7200 + i * 1800  # 2-5小时
        })
    
    print("\n测试数据准备完成:")
    print(f"  - 日期范围: {focus_data[0]['date']} 到 {focus_data[-1]['date']}")
    print(f"  - 数据点数: {len(focus_data)}")
    
    # 生成组合图表
    print("\n正在生成组合图表...")
    try:
        filepath = generator.generate_combined_chart(
            focus_data, 
            duration_data,
            title="最近7天学习概况"
        )
        print(f"✓ 图表生成成功: {filepath}")
        
        # 检查文件是否存在
        if os.path.exists(filepath):
            file_size = os.path.getsize(filepath) / 1024
            print(f"✓ 文件大小: {file_size:.1f} KB")
        else:
            print("✗ 文件不存在")
            return False
        
        # 打开图表查看
        print("\n正在打开图表...")
        import subprocess
        subprocess.Popen(['start', filepath], shell=True)
        
        print("\n" + "=" * 60)
        print("修复说明:")
        print("=" * 60)
        print("1. 中文字体修复:")
        print("   - 清除了matplotlib字体缓存")
        print("   - 使用系统中存在的字体: Microsoft YaHei, SimHei, SimSun")
        print("   - 中文文字应该正常显示（不再是方框）")
        print("\n2. 图表比例修复:")
        print("   - 使用 height_ratios=[1, 1] 确保两个子图高度相同")
        print("   - 增加整体图表大小: figsize=(12, 10)")
        print("   - 增加子图间距: hspace=0.3")
        print("   - 两个图表现在应该占据相同的空间")
        print("\n3. 视觉改进:")
        print("   - 增大标记点和线条粗细")
        print("   - 在柱状图上添加数值标签")
        print("   - 优化图例和参考线显示")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"✗ 图表生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_chart_generation()
    
    if success:
        print("\n✓ 测试完成！请查看打开的图表验证:")
        print("  1. 中文文字是否正常显示（不是方框）")
        print("  2. 两个图表是否占据相同的高度")
        print("  3. 图表是否清晰美观")
    else:
        print("\n✗ 测试失败")
    
    input("\n按回车键退出...")
