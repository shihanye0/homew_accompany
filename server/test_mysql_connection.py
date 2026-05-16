"""
测试MySQL数据库连接
"""

import pymysql
from pymysql import Error
import sys

# MySQL连接配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "root"  # 请填写你的MySQL root密码
DATABASE_NAME = "homework_accompany"

def test_connection():
    """测试数据库连接"""
    print("=" * 50)
    print("MySQL连接测试")
    print("=" * 50)
    print(f"主机: {MYSQL_HOST}")
    print(f"端口: {MYSQL_PORT}")
    print(f"用户: {MYSQL_USER}")
    print(f"数据库: {DATABASE_NAME}")
    print("=" * 50)
    print()
    
    connection = None
    try:
        # 测试连接到MySQL服务器
        print("1️⃣  测试连接到MySQL服务器...")
        connection = pymysql.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        print("   ✅ 成功连接到MySQL服务器")
        
        # 获取MySQL版本
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"   MySQL版本: {version['VERSION()']}")
        
        # 测试数据库是否存在
        print()
        print("2️⃣  检查数据库是否存在...")
        cursor.execute(f"SHOW DATABASES LIKE '{DATABASE_NAME}'")
        result = cursor.fetchone()
        
        if result:
            print(f"   ✅ 数据库 '{DATABASE_NAME}' 存在")
            
            # 切换到目标数据库
            cursor.execute(f"USE {DATABASE_NAME}")
            
            # 查看表
            print()
            print("3️⃣  检查数据表...")
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            if tables:
                print(f"   ✅ 找到 {len(tables)} 个数据表:")
                for table in tables:
                    table_name = list(table.values())[0]
                    cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
                    count = cursor.fetchone()['count']
                    print(f"      - {table_name}: {count} 条记录")
            else:
                print("   ⚠️  数据库中没有表")
                print("   提示：启动服务器后会自动创建表")
        else:
            print(f"   ❌ 数据库 '{DATABASE_NAME}' 不存在")
            print()
            print("   请运行以下命令创建数据库：")
            print("   python create_mysql_database.py")
            return False
        
        # 测试字符集
        print()
        print("4️⃣  检查字符集配置...")
        cursor.execute(
            "SELECT DEFAULT_CHARACTER_SET_NAME, DEFAULT_COLLATION_NAME "
            f"FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = '{DATABASE_NAME}'"
        )
        charset_info = cursor.fetchone()
        print(f"   字符集: {charset_info['DEFAULT_CHARACTER_SET_NAME']}")
        print(f"   排序规则: {charset_info['DEFAULT_COLLATION_NAME']}")
        
        if charset_info['DEFAULT_CHARACTER_SET_NAME'] == 'utf8mb4':
            print("   ✅ 字符集配置正确")
        else:
            print("   ⚠️  建议使用 utf8mb4 字符集")
        
        print()
        print("=" * 50)
        print("✅ 所有测试通过！数据库配置正确")
        print("=" * 50)
        print()
        print("下一步：")
        print("1. 确保 .env 文件中的数据库配置正确")
        print("2. 运行 python run_server.py 启动服务器")
        
        return True
        
    except Error as e:
        print()
        print("=" * 50)
        print("❌ 连接测试失败")
        print("=" * 50)
        print(f"错误信息: {e}")
        print()
        
        if "Access denied" in str(e):
            print("可能的原因：")
            print("1. MySQL用户名或密码错误")
            print("2. 用户没有访问权限")
            print()
            print("解决方案：")
            print("1. 检查用户名和密码是否正确")
            print("2. 在脚本中设置正确的 MYSQL_PASSWORD")
            print("3. 确保用户有足够的权限")
            
        elif "Can't connect" in str(e):
            print("可能的原因：")
            print("1. MySQL服务未启动")
            print("2. 端口号错误")
            print("3. 防火墙阻止连接")
            print()
            print("解决方案：")
            print("1. 启动MySQL服务")
            print("   Windows: services.msc 查找MySQL服务")
            print("   或运行: net start mysql")
            print("2. 检查端口是否为3306")
            print("3. 检查防火墙设置")
            
        elif "Unknown database" in str(e):
            print("可能的原因：")
            print(f"数据库 '{DATABASE_NAME}' 不存在")
            print()
            print("解决方案：")
            print("运行以下命令创建数据库：")
            print("python create_mysql_database.py")
        
        return False
        
    finally:
        if connection:
            connection.close()
            print()
            print("✅ 已关闭数据库连接")

if __name__ == "__main__":
    # 检查密码是否已设置
    if not MYSQL_PASSWORD:
        print("⚠️  未设置MySQL密码")
        password = input("请输入MySQL root密码（如果没有密码直接回车）: ")
        MYSQL_PASSWORD = password
    
    success = test_connection()
    sys.exit(0 if success else 1)
