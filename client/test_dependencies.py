"""
测试客户端依赖是否正确安装
"""

import sys

def test_dependencies():
    """测试所有依赖包"""
    print("=" * 50)
    print("客户端依赖检查")
    print("=" * 50)
    print()
    
    all_ok = True
    
    # 测试PyQt6
    print("1️⃣  测试 PyQt6...")
    try:
        from PyQt6 import QtCore, QtWidgets, QtGui
        print(f"   ✅ PyQt6 {QtCore.PYQT_VERSION_STR} 已安装")
    except ImportError as e:
        print(f"   ❌ PyQt6 未安装: {e}")
        all_ok = False
    
    # 测试OpenCV
    print()
    print("2️⃣  测试 OpenCV...")
    try:
        import cv2
        print(f"   ✅ OpenCV {cv2.__version__} 已安装")
        
        # 测试摄像头
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("   ✅ 摄像头可用")
            cap.release()
        else:
            print("   ⚠️  摄像头不可用（可能被占用或不存在）")
    except ImportError as e:
        print(f"   ❌ OpenCV 未安装: {e}")
        all_ok = False
    
    # 测试MediaPipe
    print()
    print("3️⃣  测试 MediaPipe...")
    try:
        import mediapipe as mp
        print(f"   ✅ MediaPipe {mp.__version__} 已安装")
        
        # 测试姿态检测模块
        mp_pose = mp.solutions.pose
        print("   ✅ 姿态检测模块可用")
        
        mp_face = mp.solutions.face_mesh
        print("   ✅ 面部网格模块可用")
        
        mp_hands = mp.solutions.hands
        print("   ✅ 手部检测模块可用")
    except ImportError as e:
        print(f"   ❌ MediaPipe 未安装: {e}")
        all_ok = False
    
    # 测试NumPy
    print()
    print("4️⃣  测试 NumPy...")
    try:
        import numpy as np
        print(f"   ✅ NumPy {np.__version__} 已安装")
    except ImportError as e:
        print(f"   ❌ NumPy 未安装: {e}")
        all_ok = False
    
    # 测试Pillow
    print()
    print("5️⃣  测试 Pillow...")
    try:
        from PIL import Image, ImageDraw, ImageFont
        import PIL
        print(f"   ✅ Pillow {PIL.__version__} 已安装")
    except ImportError as e:
        print(f"   ❌ Pillow 未安装: {e}")
        all_ok = False
    
    # 测试aiohttp
    print()
    print("6️⃣  测试 aiohttp...")
    try:
        import aiohttp
        print(f"   ✅ aiohttp {aiohttp.__version__} 已安装")
    except ImportError as e:
        print(f"   ❌ aiohttp 未安装: {e}")
        all_ok = False
    
    # 测试requests
    print()
    print("7️⃣  测试 requests...")
    try:
        import requests
        print(f"   ✅ requests {requests.__version__} 已安装")
    except ImportError as e:
        print(f"   ❌ requests 未安装: {e}")
        all_ok = False
    
    # 测试websocket-client
    print()
    print("8️⃣  测试 websocket-client...")
    try:
        import websocket
        print(f"   ✅ websocket-client 已安装")
    except ImportError as e:
        print(f"   ❌ websocket-client 未安装: {e}")
        all_ok = False
    
    # 总结
    print()
    print("=" * 50)
    if all_ok:
        print("✅ 所有依赖检查通过！")
        print("=" * 50)
        print()
        print("下一步：")
        print("1. 确保后端服务器已启动")
        print("2. 运行 python run_client.py 启动客户端")
        return 0
    else:
        print("❌ 部分依赖未安装")
        print("=" * 50)
        print()
        print("解决方案：")
        print("1. 运行 pip install -r requirements.txt")
        print("2. 或运行 install_dependencies.bat")
        print("3. 如果仍有问题，查看 依赖安装指南.md")
        return 1

if __name__ == "__main__":
    exit_code = test_dependencies()
    sys.exit(exit_code)
