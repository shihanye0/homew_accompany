"""
客户端启动脚本
"""

import sys
import os
from pathlib import Path

print("[run_client.py] ========== 启动脚本开始 ==========")
print(f"[run_client.py] 当前 Python: {sys.executable}")

# 自动切换到 Anaconda Python 环境（避免使用 hermes-agent venv）
_current_python = Path(sys.executable).resolve()
_conda_python = Path(r"C:\Users\Lenovo\anaconda3\python.exe").resolve()
print(f"[run_client.py] 目标 Anaconda Python: {_conda_python}")
print(f"[run_client.py] 检查是否需要切换...")

if _current_python != _conda_python and _conda_python.exists():
    print("[run_client.py] 切换到 Anaconda Python...")
    os.execv(str(_conda_python), [str(_conda_python), __file__] + sys.argv[1:])

print("[run_client.py] 使用当前 Python 环境继续...")

# 设置环境变量以减少 MediaPipe 日志输出
os.environ['GLOG_minloglevel'] = '2'  # 只显示错误
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # 减少TensorFlow日志

# 设置 UTF-8 编码（Windows）
if sys.platform == 'win32':
    # 设置控制台为 UTF-8 编码
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleOutputCP(65001)  # UTF-8
    except:
        pass

print("[run_client.py] 正在处理路径...")

# 处理 PyInstaller 打包后的路径
if hasattr(sys, 'frozen'):
    # 打包后的环境
    bundle_path = Path(sys._MEIPASS)
    # 添加打包后的 src 目录到 Python 路径
    src_path = bundle_path / 'src'
else:
    # 开发环境
    src_path = Path(__file__).parent / "src"

sys.path.insert(0, str(src_path))
print(f"[run_client.py] src_path: {src_path}")

print("[run_client.py] 正在导入 main 模块...")
from main import main
print("[run_client.py] main 模块导入成功")

if __name__ == "__main__":
    print("[run_client.py] ========== 调用 main() ==========")
    main()

