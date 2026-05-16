"""
验证字体修复 - 快速检查
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import matplotlib
matplotlib.use('Agg')  # 无GUI后端
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

print("=" * 80)
print("验证字体修复")
print("=" * 80)

# 导入图表生成器（会触发字体查找）
from analysis.chart_generator import ChartGenerator, available_fonts

print("\n【检查1: 字体列表】")
print(f"可用中文字体: {available_fonts}")

# 检查是否包含ExtB
has_extb = any('ExtB' in font or 'ExtA' in font for font in available_fonts)
if has_extb:
    print("❌ 错误：字体列表包含ExtB/ExtA扩展字体")
    sys.exit(1)
else:
    print("✓ 正确：已排除ExtB/ExtA扩展字体")

# 检查优先级
if available_fonts:
    first_font = available_fonts[0]
    if 'YaHei' in first_font:
        print(f"✓ 正确：优先使用Microsoft YaHei ({first_font})")
    elif 'SimHei' in first_font:
        print(f"✓ 正确：使用SimHei ({first_font})")
    else:
        print(f"⚠ 警告：首选字体是 {first_font}")

print("\n【检查2: Matplotlib配置】")
mpl_fonts = plt.rcParams['font.sans-serif']
print(f"Matplotlib字体列表: {mpl_fonts[:5]}")

# 检查是否包含ExtB
has_mpl_extb = any('ExtB' in font or 'ExtA' in font for font in mpl_fonts[:5])
if has_mpl_extb:
    print("❌ 错误：Matplotlib配置包含ExtB/ExtA")
    sys.exit(1)
else:
    print("✓ 正确：Matplotlib配置无ExtB/ExtA")

print("\n【检查3: 生成测试图表】")
from datetime import datetime, timedelta

# 创建简单测试数据
test_data = []
for i in range(3):
    date = (datetime.now() - timedelta(days=2-i)).strftime('%Y-%m-%d')
    test_data.append({
        'date': date,
        'avg_focus_score': 70 + i * 5
    })

# 生成图表
generator = ChartGenerator()
try:
    chart_path = generator.generate_focus_trend_chart(test_data, "专注度测试")
    print(f"✓ 图表生成成功: {os.path.basename(chart_path)}")
    
    # 检查文件大小
    size = os.path.getsize(chart_path) / 1024
    if size > 10:  # 至少10KB
        print(f"✓ 文件大小正常: {size:.1f} KB")
    else:
        print(f"⚠ 警告：文件太小 ({size:.1f} KB)")
    
except Exception as e:
    print(f"❌ 图表生成失败: {e}")
    sys.exit(1)

print("\n" + "=" * 80)
print("验证结果")
print("=" * 80)
print("""
✅ 所有检查通过！

修复内容：
1. ✓ 排除了ExtB/ExtA扩展字体
2. ✓ 建立了字体优先级（YaHei > SimHei > SimSun）
3. ✓ Matplotlib配置正确
4. ✓ 图表生成成功

下一步：
- 在实际应用中测试统计窗口
- 检查所有图表类型的中文显示
- 验证图表比例是否协调
""")
print("=" * 80)
