"""
测试所有模块导入
"""

import sys
from pathlib import Path

# 添加src到路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

print("🧪 测试模块导入...")
print("=" * 50)

# 测试工具模块
try:
    from utils.config import Config
    print("✅ utils.config 导入成功")
except Exception as e:
    print(f"❌ utils.config 导入失败: {e}")

try:
    from utils.camera import CameraManager
    print("✅ utils.camera 导入成功")
except Exception as e:
    print(f"❌ utils.camera 导入失败: {e}")

try:
    from utils.drawing import DrawingUtils
    print("✅ utils.drawing 导入成功")
except Exception as e:
    print(f"❌ utils.drawing 导入失败: {e}")

# 测试核心模块
try:
    from core.pose_detector import PoseDetector
    print("✅ core.pose_detector 导入成功")
except Exception as e:
    print(f"❌ core.pose_detector 导入失败: {e}")

try:
    from core.focus_analyzer import FocusAnalyzer
    print("✅ core.focus_analyzer 导入成功")
except Exception as e:
    print(f"❌ core.focus_analyzer 导入失败: {e}")

# 测试数据模块
try:
    from data.local_db import DatabaseManager
    print("✅ data.local_db 导入成功")
except Exception as e:
    print(f"❌ data.local_db 导入失败: {e}")

try:
    from data.session_manager import SessionManager
    print("✅ data.session_manager 导入成功")
except Exception as e:
    print(f"❌ data.session_manager 导入失败: {e}")

# 测试API模块
try:
    from api.http_client import APIClient
    print("✅ api.http_client 导入成功")
except Exception as e:
    print(f"❌ api.http_client 导入失败: {e}")

# 测试UI模块
try:
    from ui.login_window import LoginWindow
    print("✅ ui.login_window 导入成功")
except Exception as e:
    print(f"❌ ui.login_window 导入失败: {e}")

try:
    from ui.main_window import MainWindow
    print("✅ ui.main_window 导入成功")
except Exception as e:
    print(f"❌ ui.main_window 导入失败: {e}")

try:
    from ui.components.camera_widget import CameraWidget
    print("✅ ui.components.camera_widget 导入成功")
except Exception as e:
    print(f"❌ ui.components.camera_widget 导入失败: {e}")

try:
    from ui.components.status_widget import StatusWidget
    print("✅ ui.components.status_widget 导入成功")
except Exception as e:
    print(f"❌ ui.components.status_widget 导入失败: {e}")

print("=" * 50)
print("✅ 导入测试完成！")
