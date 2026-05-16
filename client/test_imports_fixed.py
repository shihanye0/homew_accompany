"""
测试导入路径是否正确
"""

import sys
from pathlib import Path

# 添加src目录到Python路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

print("=" * 60)
print("测试导入路径修复")
print("=" * 60)

# 测试1: 导入camera_widget
print("\n1. 测试导入 camera_widget...")
try:
    from ui.components.camera_widget import CameraWidget
    print("   ✅ camera_widget 导入成功")
except Exception as e:
    print(f"   ❌ camera_widget 导入失败: {e}")

# 测试2: 导入status_widget
print("\n2. 测试导入 status_widget...")
try:
    from ui.components.status_widget import StatusWidget
    print("   ✅ status_widget 导入成功")
except Exception as e:
    print(f"   ❌ status_widget 导入失败: {e}")

# 测试3: 导入main_window
print("\n3. 测试导入 main_window...")
try:
    from ui.main_window import MainWindow
    print("   ✅ main_window 导入成功")
except Exception as e:
    print(f"   ❌ main_window 导入失败: {e}")

# 测试4: 导入login_window
print("\n4. 测试导入 login_window...")
try:
    from ui.login_window import LoginWindow
    print("   ✅ login_window 导入成功")
except Exception as e:
    print(f"   ❌ login_window 导入失败: {e}")

# 测试5: 导入main
print("\n5. 测试导入 main...")
try:
    from main import main
    print("   ✅ main 导入成功")
except Exception as e:
    print(f"   ❌ main 导入失败: {e}")

print("\n" + "=" * 60)
print("导入测试完成！")
print("=" * 60)
