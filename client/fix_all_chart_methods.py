"""
一次性修复所有图表方法的中文字体问题
"""
import sys
sys.path.insert(0, 'src')

# 读取当前文件
with open('src/analysis/chart_generator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 需要修复的方法列表
methods_to_fix = [
    'generate_posture_pie_chart',
    'generate_time_heatmap',
    'generate_radar_chart',
    'generate_combined_chart'
]

# 在每个方法的开始添加字体设置
font_setup = """        # 强制设置中文字体
        plt.rcParams['font.sans-serif'] = available_fonts + ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        """

# 检查哪些方法还没有字体设置
for method in methods_to_fix:
    # 查找方法定义
    method_start = content.find(f'def {method}(')
    if method_start == -1:
        print(f"✗ 未找到方法: {method}")
        continue
    
    # 查找方法体开始（第一个三引号结束后）
    docstring_end = content.find('"""', method_start + 20)
    if docstring_end == -1:
        print(f"✗ 未找到方法文档字符串结束: {method}")
        continue
    
    # 检查是否已经有字体设置
    next_line_start = content.find('\n', docstring_end) + 1
    next_100_chars = content[next_line_start:next_line_start+200]
    
    if '强制设置中文字体' in next_100_chars or 'plt.rcParams[\'font.sans-serif\']' in next_100_chars:
        print(f"✓ {method} 已经有字体设置")
    else:
        print(f"⚠ {method} 需要添加字体设置")
        # 在这里插入字体设置
        insert_pos = next_line_start
        content = content[:insert_pos] + font_setup + content[insert_pos:]

# 保存修复后的文件
with open('src/analysis/chart_generator.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✓ 所有方法已修复")
print("请重新运行测试验证修复效果")
