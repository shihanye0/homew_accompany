"""
测试异步报告生成功能
"""

import sys
import os
import time
import asyncio
from datetime import datetime

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from analysis.report_generator import ReportGenerator


async def test_async_daily_report():
    """测试异步每日报告生成"""
    print("=" * 60)
    print("测试异步每日报告生成")
    print("=" * 60)
    
    generator = ReportGenerator()
    
    # 准备测试数据
    user_info = {
        'username': 'test_user',
        'real_name': '测试用户'
    }
    
    stats = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'session_count': 3,
        'total_duration': 7200,  # 2小时
        'focus_duration': 5400,  # 1.5小时
        'avg_focus_score': 75.5,
        'max_focus_score': 90.0,
        'min_focus_score': 60.0,
        'posture_alerts': 5,
        'head_down_count': 2,
        'laying_count': 1,
        'look_around_count': 2,
        'leave_seat_count': 0,
        'efficiency_score': 78.5,
        'health_score': 85.0
    }
    
    charts = {}
    
    # 测试异步生成
    print("\n异步生成报告...")
    start_time = time.time()
    
    try:
        report_path = await generator.generate_daily_report_async(
            user_info, stats, charts
        )
        
        elapsed = time.time() - start_time
        print(f"生成完成,耗时: {elapsed*1000:.2f}ms")
        print(f"报告路径: {report_path}")
        
        # 验证文件存在
        assert os.path.exists(report_path), "报告文件不存在"
        
        # 验证文件大小
        file_size = os.path.getsize(report_path)
        print(f"文件大小: {file_size} bytes")
        assert file_size > 0, "报告文件为空"
        
        print("\n✓ 异步每日报告生成测试通过")
        
    finally:
        generator.close()


async def test_concurrent_report_generation():
    """测试并发报告生成"""
    print("\n" + "=" * 60)
    print("测试并发报告生成")
    print("=" * 60)
    
    generator = ReportGenerator()
    
    # 准备多个测试数据
    test_data = []
    for i in range(3):
        user_info = {
            'username': f'test_user_{i}',
            'real_name': f'测试用户{i}'
        }
        
        stats = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'session_count': i + 1,
            'total_duration': 3600 * (i + 1),
            'focus_duration': 2700 * (i + 1),
            'avg_focus_score': 70.0 + i * 5,
            'max_focus_score': 85.0 + i * 5,
            'min_focus_score': 55.0 + i * 5,
            'posture_alerts': i + 2,
            'head_down_count': i,
            'laying_count': 0,
            'look_around_count': i + 1,
            'leave_seat_count': 0,
            'efficiency_score': 75.0 + i * 3,
            'health_score': 80.0 + i * 2
        }
        
        test_data.append((user_info, stats, {}))
    
    # 并发生成报告
    print(f"\n并发生成{len(test_data)}个报告...")
    start_time = time.time()
    
    try:
        tasks = [
            generator.generate_daily_report_async(user_info, stats, charts)
            for user_info, stats, charts in test_data
        ]
        
        report_paths = await asyncio.gather(*tasks)
        
        elapsed = time.time() - start_time
        print(f"全部完成,总耗时: {elapsed*1000:.2f}ms")
        print(f"平均耗时: {elapsed*1000/len(test_data):.2f}ms/个")
        
        # 验证所有报告
        for i, path in enumerate(report_paths):
            assert os.path.exists(path), f"报告{i}文件不存在"
            print(f"报告{i}: {path}")
        
        print(f"\n✓ 并发报告生成测试通过")
        
    finally:
        generator.close()


async def test_performance_comparison():
    """测试性能对比"""
    print("\n" + "=" * 60)
    print("测试性能对比(同步 vs 异步)")
    print("=" * 60)
    
    generator = ReportGenerator()
    
    # 准备测试数据
    user_info = {
        'username': 'test_user',
        'real_name': '测试用户'
    }
    
    stats = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'session_count': 5,
        'total_duration': 10800,
        'focus_duration': 8100,
        'avg_focus_score': 80.0,
        'max_focus_score': 95.0,
        'min_focus_score': 65.0,
        'posture_alerts': 8,
        'head_down_count': 3,
        'laying_count': 2,
        'look_around_count': 3,
        'leave_seat_count': 0,
        'efficiency_score': 82.0,
        'health_score': 88.0
    }
    
    charts = {}
    
    try:
        # 测试同步生成
        print("\n同步生成报告...")
        start_time = time.time()
        sync_path = generator.generate_daily_report(user_info, stats, charts)
        sync_time = time.time() - start_time
        print(f"同步耗时: {sync_time*1000:.2f}ms")
        
        # 测试异步生成
        print("\n异步生成报告...")
        start_time = time.time()
        async_path = await generator.generate_daily_report_async(user_info, stats, charts)
        async_time = time.time() - start_time
        print(f"异步耗时: {async_time*1000:.2f}ms")
        
        # 对比
        print(f"\n性能对比:")
        print(f"  同步: {sync_time*1000:.2f}ms")
        print(f"  异步: {async_time*1000:.2f}ms")
        if sync_time > 0:
            speedup = sync_time / async_time if async_time > 0 else float('inf')
            print(f"  提升: {speedup:.2f}x")
        
        # 验证文件
        assert os.path.exists(sync_path), "同步报告文件不存在"
        assert os.path.exists(async_path), "异步报告文件不存在"
        
        print("\n✓ 性能对比测试通过")
        
    finally:
        generator.close()


async def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("异步报告生成功能测试")
    print("=" * 60)
    
    try:
        await test_async_daily_report()
        await test_concurrent_report_generation()
        await test_performance_comparison()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试通过")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    exit(asyncio.run(main()))
