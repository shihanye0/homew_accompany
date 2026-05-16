"""测试服务器API"""
import requests
import json

print("=== 测试服务器健康检查 ===")
try:
    response = requests.get("http://localhost:8000/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
except Exception as e:
    print(f"✗ 健康检查失败: {e}")

print("\n=== 测试登录API ===")
try:
    response = requests.post(
        "http://localhost:8000/api/v1/auth/login",
        data={
            "username": "user1",
            "password": "password123"
        }
    )
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        print(f"✓ 登录成功")
        print(f"Token: {response.json()['access_token'][:50]}...")
    else:
        print(f"✗ 登录失败")
        print(f"响应: {response.text}")
except Exception as e:
    print(f"✗ 登录请求失败: {e}")
    import traceback
    traceback.print_exc()

print("\n=== 测试错误密码 ===")
try:
    response = requests.post(
        "http://localhost:8000/api/v1/auth/login",
        data={
            "username": "user1",
            "password": "wrongpassword"
        }
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.text}")
except Exception as e:
    print(f"✗ 请求失败: {e}")
