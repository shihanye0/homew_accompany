"""
简单的字体测试
"""
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 查找中文字体
print("查找系统中的中文字体...")
chinese_fonts = []
for font in fm.fontManager.ttflist:
    if 'YaHei' in font.name or 'SimHei' in font.name or 'SimSun' in font.name:
        chinese_fonts.append((font.name, font.fname))

print(f"\n找到 {len(set([f[0] for f in chinese_fonts]))} 个中文字体:")
for name in set([f[0] for f in chinese_fonts]):
    print(f"  - {name}")

# 测试每个字体
if chinese_fonts:
    test_font = chinese_fonts[0][0]
    print(f"\n使用字体测试: {test_font}")
    
    # 创建简单图表
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = [test_font]
    plt.rcParams['axes.unicode_minus'] = False
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot([1, 2, 3], [1, 4, 2], marker='o', label='测试数据')
    ax.set_title('中文标题测试', fontsize=16)
    ax.set_xlabel('横轴标签', fontsize=12)
    ax.set_ylabel('纵轴标签', fontsize=12)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 保存
    import tempfile
    import os
    filepath = os.path.join(tempfile.gettempdir(), 'font_test.png')
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✓ 测试图表已保存: {filepath}")
    print(f"✓ 文件大小: {os.path.getsize(filepath)/1024:.1f} KB")
    
    # 打开查看
    import subprocess
    subprocess.Popen(['start', filepath], shell=True)
    print("\n请查看打开的图片，确认中文是否正常显示")
else:
    print("\n✗ 未找到中文字体")
