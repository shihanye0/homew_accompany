"""
创建MySQL数据库脚本
"""

import pymysql
from pymysql import Error

# MySQL连接配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "root"  # 请填写你的MySQL root密码
DATABASE_NAME = "homework_accompany"

def create_database():
    """创建数据库"""
    connection = None
    try:
        # 连接到MySQL服务器（不指定数据库）
        print(f"正在连接到MySQL服务器 {MYSQL_HOST}:{MYSQL_PORT}...")
        connection = pymysql.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        print("✅ 成功连接到MySQL服务器")
        
        # 创建游标
        cursor = connection.cursor()
        
        # 检查数据库是否存在
        cursor.execute(f"SHOW DATABASES LIKE '{DATABASE_NAME}'")
        result = cursor.fetchone()
        
        if result:
            print(f"⚠️  数据库 '{DATABASE_NAME}' 已存在")
            response = input("是否删除并重新创建？(y/n): ")
            if response.lower() == 'y':
                cursor.execute(f"DROP DATABASE {DATABASE_NAME}")
                print(f"✅ 已删除旧数据库 '{DATABASE_NAME}'")
            else:
                print("保留现有数据库")
                return
        
        # 创建数据库
        cursor.execute(
            f"CREATE DATABASE {DATABASE_NAME} "
            f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        print(f"✅ 成功创建数据库 '{DATABASE_NAME}'")
        
        # 验证数据库创建
        cursor.execute(f"USE {DATABASE_NAME}")
        cursor.execute("SELECT DATABASE()")
        current_db = cursor.fetchone()
        print(f"✅ 当前数据库: {current_db['DATABASE()']}")
        
        print("\n" + "=" * 50)
        print("数据库创建成功！")
        print("=" * 50)
        print(f"数据库名称: {DATABASE_NAME}")
        print(f"字符集: utf8mb4")
        print(f"排序规则: utf8mb4_unicode_ci")
        print("\n下一步：")
        print("1. 在 server/.env 文件中配置数据库连接")
        print("2. 运行 python run_server.py 启动服务器")
        print("3. 数据库表将自动创建")
        
    except Error as e:
        print(f"❌ 错误: {e}")
        if "Access denied" in str(e):
            print("\n提示：请检查MySQL用户名和密码是否正确")
            print("请在脚本中设置正确的 MYSQL_PASSWORD")
        elif "Can't connect" in str(e):
            print("\n提示：请确保MySQL服务正在运行")
            print("Windows: 检查服务管理器中的MySQL服务")
    
    finally:
        if connection:
            connection.close()
            print("\n✅ 已关闭数据库连接")

if __name__ == "__main__":
    print("=" * 50)
    print("MySQL数据库创建工具")
    print("=" * 50)
    print(f"主机: {MYSQL_HOST}")
    print(f"端口: {MYSQL_PORT}")
    print(f"用户: {MYSQL_USER}")
    print(f"数据库名: {DATABASE_NAME}")
    print("=" * 50)
    print()
    
    # 检查密码是否已设置
    if not MYSQL_PASSWORD:
        print("⚠️  警告：未设置MySQL密码")
        password = input("请输入MySQL root密码（如果没有密码直接回车）: ")
        MYSQL_PASSWORD = password
    
    create_database()
