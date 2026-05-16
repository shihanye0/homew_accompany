@echo off
chcp 65001 >nul
echo =========================================
echo   作业陪伴系统 - 一键打包工具
echo =========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

:: 检查 PyInstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 PyInstaller...
    pip install pyinstaller
)

:: 执行打包
echo [步骤 1/2] 清理旧文件...
python build_client.py clean

echo.
echo [步骤 2/2] 执行打包（这可能需要 5-15 分钟）...
echo.
python build_client.py build

echo.
echo =========================================
echo   操作完成！
echo   输出位置: dist\HomeworkAccompany\
echo =========================================

pause