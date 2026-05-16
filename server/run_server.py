"""
服务器启动脚本
"""

import sys
import os
from pathlib import Path

# 自动切换到 Anaconda Python 环境（避免使用 hermes-agent venv）
_current_python = Path(sys.executable).resolve()
_conda_python = Path(r"C:\Users\Lenovo\anaconda3\python.exe").resolve()
if _current_python != _conda_python and _conda_python.exists():
    os.execv(str(_conda_python), [str(_conda_python), __file__] + sys.argv[1:])

import uvicorn
from app.config import settings

if __name__ == "__main__":
    print(f"[启动] {settings.APP_NAME} 服务器...")
    print(f"[地址] http://localhost:8000")
    print(f"[文档] http://localhost:8000/docs")
    print(f"[调试] {settings.DEBUG}")
    print("-" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
