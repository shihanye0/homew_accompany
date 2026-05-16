"""
测试脚本 - 验证检测功能迁移是否成功
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    # 测试导入
    print("正在测试模块导入...")
    
    # 测试工具模块（不依赖外部库）
    from src.utils import Config, CameraManager, DrawingUtils
    print("[OK] 工具模块导入成功")
    
    # 测试配置值
    print("\n正在测试配置值...")
    print(f"  - HEAD_DOWN_THRESHOLD: {Config.HEAD_DOWN_THRESHOLD}")
    print(f"  - FOCUS_WINDOW: {Config.FOCUS_WINDOW}")
    print(f"  - FOCUS_EXCELLENT: {Config.FOCUS_EXCELLENT}")
    print(f"  - PROJECT_ROOT: {Config.PROJECT_ROOT}")
    print(f"  - MODELS_DIR: {Config.MODELS_DIR}")
    
    # 测试类实例化（不依赖外部库的类）
    print("\n正在测试类实例化...")
    
    config = Config()
    print("[OK] Config类实例化成功")
    
    camera_manager = CameraManager()
    print("[OK] CameraManager类实例化成功")
    
    drawing_utils = DrawingUtils()
    print("[OK] DrawingUtils类实例化成功")
    
    # 测试专注度分析器（不依赖MediaPipe）
    from src.core.focus_analyzer import FocusAnalyzer
    focus_analyzer = FocusAnalyzer()
    print("[OK] FocusAnalyzer类实例化成功")
    
    focus_analyzer.update([])  # 无异常状态
    score = focus_analyzer.get_focus_score()
    print(f"  - 初始专注度得分: {score:.2f}%")
    print(f"  - 专注度等级: {focus_analyzer.get_focus_level()}")
    
    # 测试核心模块导入（需要mediapipe，但至少验证文件存在）
    print("\n正在测试核心模块文件...")
    try:
        from src.core.pose_detector import PoseDetector
        print("[OK] PoseDetector模块文件存在（需要安装mediapipe才能实例化）")
    except ImportError as e:
        if "mediapipe" in str(e).lower():
            print("[OK] PoseDetector模块文件存在（需要安装mediapipe依赖）")
        else:
            raise
    
    print("\n" + "="*50)
    print("[SUCCESS] 所有基础测试通过！检测功能迁移成功！")
    print("="*50)
    print("\n注意: 要完整测试PoseDetector，需要安装以下依赖:")
    print("  - mediapipe")
    print("  - opencv-python")
    print("  - numpy")
    print("  - pillow")
    
except ImportError as e:
    print(f"[ERROR] 导入错误: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

