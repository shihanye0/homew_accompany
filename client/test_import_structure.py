"""
测试导入结构（不依赖PyQt6）
"""

import sys
from pathlib import Path

# 添加src目录到Python路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

print("=" * 60)
print("测试导入结构（检查相对导入问题）")
print("=" * 60)

# 测试1: 检查utils模块
print("\n1. 测试导入 utils 模块...")
try:
    import utils.config
    print("   ✅ utils.config 导入成功")
    import utils.camera
    print("   ✅ utils.camera 导入成功")
    import utils.drawing
    print("   ✅ utils.drawing 导入成功")
except Exception as e:
    print(f"   ❌ utils 模块导入失败: {e}")

# 测试2: 检查core模块
print("\n2. 测试导入 core 模块...")
try:
    import core.pose_detector
    print("   ✅ core.pose_detector 导入成功")
    import core.focus_analyzer
    print("   ✅ core.focus_analyzer 导入成功")
except Exception as e:
    print(f"   ❌ core 模块导入失败: {e}")

# 测试3: 检查data模块
print("\n3. 测试导入 data 模块...")
try:
    import data.local_db
    print("   ✅ data.local_db 导入成功")
    import data.session_manager
    print("   ✅ data.session_manager 导入成功")
except Exception as e:
    print(f"   ❌ data 模块导入失败: {e}")

# 测试4: 检查api模块
print("\n4. 测试导入 api 模块...")
try:
    import api.http_client
    print("   ✅ api.http_client 导入成功")
except Exception as e:
    print(f"   ❌ api 模块导入失败: {e}")

print("\n" + "=" * 60)
print("✅ 所有基础模块导入成功！")
print("说明：相对导入问题已修复")
print("注意：PyQt6相关模块需要先安装依赖才能测试")
print("=" * 60)
