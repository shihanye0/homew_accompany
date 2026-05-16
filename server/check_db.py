"""检查数据库内容"""
import sqlite3
import sys

try:
    conn = sqlite3.connect('homework_accompany.db')
    cursor = conn.cursor()
    
    # 检查用户表
    cursor.execute('SELECT id, username, phone FROM users')
    users = cursor.fetchall()
    
    print("=== 数据库用户列表 ===")
    if users:
        for user in users:
            print(f"ID: {user[0]}, 用户名: {user[1]}, 手机: {user[2]}")
    else:
        print("数据库中没有用户数据！")
    
    conn.close()
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
