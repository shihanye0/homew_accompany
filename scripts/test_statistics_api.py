"""
测试统计API
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api/v1"

def test_statistics_api():
    """测试统计API"""
    
    print("=" * 60)
    print("统计API测试")
    print("=" * 60)
    
    # 1. 登录获取token
    print("\n1. 登录获取token...")
    login_data = {
        "username": "user1",
        "password": "password123"
    }
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        data=login_data  # 使用data而不是json
    )
    if response.status_code != 200:
        print(f"✗ 登录失败: {response.text}")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✓ 登录成功，获取token")
    
    # 2. 测试每日统计
    print("\n2. 测试每日统计...")
    today = datetime.now().strftime('%Y-%m-%d')
    response = requests.get(
        f"{BASE_URL}/statistics/daily",
        params={"date": today},
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ 每日统计获取成功")
        print(f"  日期: {data['data']['date']}")
        print(f"  学习时长: {data['data']['total_duration']}秒")
        print(f"  平均专注度: {data['data']['avg_focus_score']}%")
        print(f"  效率得分: {data['data']['efficiency_score']}")
        print(f"  健康得分: {data['data']['health_score']}")
    else:
        print(f"✗ 每日统计获取失败: {response.text}")
    
    # 3. 测试每周统计
    print("\n3. 测试每周统计...")
    now = datetime.now()
    year = now.year
    week = now.isocalendar()[1]
    
    response = requests.get(
        f"{BASE_URL}/statistics/weekly",
        params={"year": year, "week": week},
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ 每周统计获取成功")
        print(f"  年份: {data['data']['year']}")
        print(f"  周数: {data['data']['week']}")
        print(f"  学习时长: {data['data']['total_duration']}秒")
        print(f"  平均专注度: {data['data']['avg_focus_score']}%")
        print(f"  学习天数: {data['data']['study_days']}")
    else:
        print(f"✗ 每周统计获取失败: {response.text}")
    
    # 4. 测试每月统计
    print("\n4. 测试每月统计...")
    year = now.year
    month = now.month
    
    response = requests.get(
        f"{BASE_URL}/statistics/monthly",
        params={"year": year, "month": month},
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ 每月统计获取成功")
        print(f"  年份: {data['data']['year']}")
        print(f"  月份: {data['data']['month']}")
        print(f"  学习时长: {data['data']['total_duration']}秒")
        print(f"  平均专注度: {data['data']['avg_focus_score']}%")
        print(f"  学习天数: {data['data']['study_days']}")
    else:
        print(f"✗ 每月统计获取失败: {response.text}")
    
    # 5. 测试专注度趋势
    print("\n5. 测试专注度趋势...")
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d')
    
    response = requests.get(
        f"{BASE_URL}/statistics/focus-trend",
        params={"start_date": start_date, "end_date": end_date},
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ 专注度趋势获取成功")
        print(f"  数据点数: {len(data['data'])}")
        if data['data']:
            print(f"  示例数据: {data['data'][0]}")
    else:
        print(f"✗ 专注度趋势获取失败: {response.text}")
    
    # 6. 测试时间分布
    print("\n6. 测试学习时间分布...")
    response = requests.get(
        f"{BASE_URL}/statistics/time-distribution",
        params={"start_date": start_date, "end_date": end_date},
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ 时间分布获取成功")
        print(f"  数据点数: {len(data['data'])}")
        if data['data']:
            print(f"  示例数据: {data['data'][0]}")
    else:
        print(f"✗ 时间分布获取失败: {response.text}")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)


if __name__ == "__main__":
    test_statistics_api()
