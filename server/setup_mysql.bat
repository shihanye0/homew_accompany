@echo off
chcp 65001 >nul
echo ========================================
echo MySQL数据库配置工具
echo ========================================
echo.

echo 步骤1：安装MySQL驱动...
pip install pymysql cryptography
if %errorlevel% neq 0 (
    echo ❌ 安装失败，请检查pip是否正常
    pause
    exit /b 1
)
echo ✅ MySQL驱动安装成功
echo.

echo 步骤2：创建数据库...
python create_mysql_database.py
if %errorlevel% neq 0 (
    echo ❌ 数据库创建失败
    echo 请检查：
    echo 1. MySQL服务是否运行
    echo 2. 用户名密码是否正确
    echo 3. 是否有创建数据库的权限
    pause
    exit /b 1
)
echo.

echo ========================================
echo ✅ 配置完成！
echo ========================================
echo.
echo 下一步：
echo 1. 检查 .env 文件中的数据库配置
echo 2. 运行 python run_server.py 启动服务器
echo.
pause
