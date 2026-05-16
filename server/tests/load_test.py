"""
Locust压力测试脚本
用于测试API性能和并发处理能力

运行方式:
1. 启动服务器: python server/run_server.py
2. 运行压力测试: locust -f server/tests/load_test.py --host=http://localhost:8000
3. 打开浏览器访问: http://localhost:8089
4. 设置用户数和增长率,开始测试

测试目标:
- 100并发用户
- P95响应时间 < 200ms
- 错误率 < 1%
"""

from locust import HttpUser, task, between, events
import json
import random
from datetime import datetime, timedelta


class HomeworkAccompanyUser(HttpUser):
    """作业陪伴系统用户模拟"""
    
    # 用户等待时间(秒)
    wait_time = between(1, 3)
    
    def on_start(self):
        """用户启动时执行 - 注册和登录"""
        # 生成随机用户名
        self.username = f"test_user_{random.randint(10000, 99999)}"
        self.password = "Test123456"
        self.user_id = None
        self.token = None
        self.child_id = None
        
        # 注册用户
        self.register()
        
        # 登录获取token
        self.login()
    
    def register(self):
        """注册新用户"""
        response = self.client.post(
            "/api/v1/auth/register",
            json={
                "username": self.username,
                "password": self.password,
                "nickname": f"测试用户{self.username}",
                "role": random.choice(["student", "parent"])
            },
            name="注册用户"
        )
        
        if response.status_code == 200:
            data = response.json()
            self.user_id = data.get("id")
            self.token = data.get("access_token")
    
    def login(self):
        """用户登录"""
        if self.token:
            # 已经有token,跳过登录
            return
        
        response = self.client.post(
            "/api/v1/auth/login",
            data={
                "username": self.username,
                "password": self.password
            },
            name="用户登录"
        )
        
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.user_id = data.get("user_id")
    
    def get_headers(self):
        """获取认证头"""
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}
    
    @task(10)
    def get_user_profile(self):
        """获取用户信息 - 高频操作"""
        if not self.user_id:
            return
        
        self.client.get(
            f"/api/v1/users/{self.user_id}",
            headers=self.get_headers(),
            name="获取用户信息"
        )
    
    @task(8)
    def create_session(self):
        """创建学习会话 - 中频操作"""
        if not self.user_id:
            return
        
        response = self.client.post(
            "/api/v1/sessions/",
            json={
                "user_id": self.user_id,
                "start_time": datetime.now().isoformat(),
                "local_session_id": f"local_{random.randint(1000, 9999)}"
            },
            headers=self.get_headers(),
            name="创建学习会话"
        )
        
        if response.status_code == 200:
            # 保存会话ID用于后续操作
            data = response.json()
            self.session_id = data.get("id")
    
    @task(15)
    def update_focus_score(self):
        """更新专注度 - 最高频操作"""
        if not self.user_id:
            return
        
        self.client.post(
            "/api/v1/statistics/focus",
            json={
                "user_id": self.user_id,
                "focus_score": random.uniform(60, 100),
                "timestamp": datetime.now().isoformat()
            },
            headers=self.get_headers(),
            name="更新专注度"
        )
    
    @task(12)
    def update_posture(self):
        """更新姿态 - 高频操作"""
        if not self.user_id:
            return
        
        postures = ["normal", "head_down", "laying", "looking_away", "standing"]
        
        self.client.post(
            "/api/v1/statistics/posture",
            json={
                "user_id": self.user_id,
                "posture_type": random.choice(postures),
                "confidence": random.uniform(0.7, 1.0),
                "timestamp": datetime.now().isoformat()
            },
            headers=self.get_headers(),
            name="更新姿态"
        )
    
    @task(5)
    def get_statistics(self):
        """获取统计数据 - 中频操作"""
        if not self.user_id:
            return
        
        # 获取最近7天的统计
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        self.client.get(
            f"/api/v1/statistics/user/{self.user_id}",
            params={
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            },
            headers=self.get_headers(),
            name="获取统计数据"
        )
    
    @task(3)
    def send_message(self):
        """发送消息 - 低频操作"""
        if not self.user_id:
            return
        
        # 随机选择一个接收者(实际场景中应该是绑定的家长或孩子)
        to_user_id = random.randint(1, 100)
        
        self.client.post(
            "/api/v1/messages/",
            json={
                "from_user_id": self.user_id,
                "to_user_id": to_user_id,
                "content": f"测试消息 {random.randint(1000, 9999)}",
                "message_type": "text"
            },
            headers=self.get_headers(),
            name="发送消息"
        )
    
    @task(4)
    def get_messages(self):
        """获取消息列表 - 中低频操作"""
        if not self.user_id:
            return
        
        self.client.get(
            f"/api/v1/messages/user/{self.user_id}",
            params={"limit": 20},
            headers=self.get_headers(),
            name="获取消息列表"
        )
    
    @task(2)
    def get_settings(self):
        """获取设置 - 低频操作"""
        if not self.user_id:
            return
        
        self.client.get(
            f"/api/v1/settings/{self.user_id}",
            headers=self.get_headers(),
            name="获取设置"
        )
    
    @task(2)
    def update_settings(self):
        """更新设置 - 低频操作"""
        if not self.user_id:
            return
        
        self.client.put(
            f"/api/v1/settings/{self.user_id}",
            json={
                "alert_enabled": random.choice([True, False]),
                "alert_interval": random.choice([5, 10, 15]),
                "focus_threshold": random.randint(60, 80),
                "sound_enabled": random.choice([True, False])
            },
            headers=self.get_headers(),
            name="更新设置"
        )
    
    @task(1)
    def get_performance_metrics(self):
        """获取性能指标 - 低频操作"""
        self.client.get(
            "/api/v1/monitoring/performance",
            headers=self.get_headers(),
            name="获取性能指标"
        )
    
    @task(1)
    def health_check(self):
        """健康检查 - 低频操作"""
        self.client.get(
            "/api/v1/health",
            name="健康检查"
        )


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """测试开始时执行"""
    print("=" * 60)
    print("🚀 开始压力测试")
    print("=" * 60)
    print(f"目标主机: {environment.host}")
    print(f"测试目标:")
    print(f"  - 100并发用户")
    print(f"  - P95响应时间 < 200ms")
    print(f"  - 错误率 < 1%")
    print("=" * 60)


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """测试结束时执行"""
    print("=" * 60)
    print("✅ 压力测试完成")
    print("=" * 60)
    
    # 获取统计信息
    stats = environment.stats
    
    print(f"\n📊 测试结果汇总:")
    print(f"  总请求数: {stats.total.num_requests}")
    print(f"  失败请求数: {stats.total.num_failures}")
    print(f"  错误率: {stats.total.fail_ratio * 100:.2f}%")
    print(f"  平均响应时间: {stats.total.avg_response_time:.2f}ms")
    print(f"  P50响应时间: {stats.total.get_response_time_percentile(0.5):.2f}ms")
    print(f"  P95响应时间: {stats.total.get_response_time_percentile(0.95):.2f}ms")
    print(f"  P99响应时间: {stats.total.get_response_time_percentile(0.99):.2f}ms")
    print(f"  最大响应时间: {stats.total.max_response_time:.2f}ms")
    print(f"  RPS: {stats.total.total_rps:.2f}")
    
    # 验证性能指标
    p95_time = stats.total.get_response_time_percentile(0.95)
    fail_ratio = stats.total.fail_ratio
    
    print(f"\n🎯 性能指标验证:")
    
    if p95_time < 200:
        print(f"  ✅ P95响应时间: {p95_time:.2f}ms < 200ms (达标)")
    else:
        print(f"  ❌ P95响应时间: {p95_time:.2f}ms >= 200ms (未达标)")
    
    if fail_ratio < 0.01:
        print(f"  ✅ 错误率: {fail_ratio * 100:.2f}% < 1% (达标)")
    else:
        print(f"  ❌ 错误率: {fail_ratio * 100:.2f}% >= 1% (未达标)")
    
    print("=" * 60)


if __name__ == "__main__":
    import os
    os.system("locust -f server/tests/load_test.py --host=http://localhost:8000")
