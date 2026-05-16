@echo off
chcp 65001 >nul
title 作业陪伴系统 - 服务器

echo ========================================
echo     作业陪伴系统 - 服务器启动中...
echo ========================================
echo.

REM 使用 Anaconda 的 Python 运行服务器
cd /d "%~dp0"
"C:\Users\Lenovo\anaconda3\python.exe" run_server.py

pause