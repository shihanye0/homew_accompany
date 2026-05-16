"""
测试统计窗口图表显示
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt6.QtWidgets import QApplication
from ui.statistics_window import StatisticsWindow

print("=" * 80)
print("测试统计窗口图表显示")
print("=" * 80)

# 模拟用户信息
user_info = {
    'id': 1,
    'username': 'user1',
    'nickname': '测试用户'
}

print("\n【步骤1: 创建应用】")
app = QApplication(sys.argv)
print("✓ QApplication创建成功")

print("\n【步骤2: 创建统计窗口】")
try:
    window = StatisticsWindow(user_info)
    print("✓ 统计窗口创建成功")
    print(f"  - 用户ID: {window.user_id}")
    print(f"  - 图表生成器: {type(window.chart_generator).__name__}")
    print(f"  - 报告生成器: {type(window.report_generator).__name__}")
except Exception as e:
    print(f"✗ 创建失败: {e}")
    sys.exit(1)

print("\n【步骤3: 显示窗口】")
window.show()
print("✓ 窗口已显示")

print("\n" + "=" * 80)
print("测试说明")
print("=" * 80)
print("""
窗口已打开，请执行以下操作：

1. 点击"查询"按钮加载今日统计
2. 检查图表是否正常显示：
   ✓ 中文标题、坐标轴、图例是否正常显示
   ✓ 图表比例是否协调
   ✓ 时间热力图标签是否被遮盖
   
3. 尝试切换统计类型：
   - 每日统计
   - 每周统计
   - 每月统计
   
4. 检查所有图表类型是否都正常

5. 关闭窗口退出测试

如果所有检查通过，说明修复成功！
""")
print("=" * 80)

sys.exit(app.exec())
