"""
测试统计计算器
"""

import sys
import os
from datetime import datetime, timedelta

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from analysis.statistics_calculator import StatisticsCalculator


def test_statistics_calculator():
    """测试统计计算器"""
    
    print("=" * 60)
    print("测试统计计算器")
    print("=" * 60)
    
    # 创建统计计算器
    calculator = StatisticsCalculator()
    
    # 测试每日统计
    print("\n1. 测试每日统计")
    print("-" * 60)
    
    today = datetime.now().strftime('%Y-%m-%d')
    user_id = 1  # 假设用户ID为1
    
    try:
        daily_stats = calculator.calculate_daily_stats(user_id, today)
        print(f"日期: {daily_stats['date']}")
        print(f"学习会话数: {daily_stats['session_count']}")
        print(f"总学习时长: {daily_stats['total_duration']}秒 ({daily_stats['total_duration']/3600:.2f}小时)")
        print(f"专注时长: {daily_stats['focus_duration']}秒")
        print(f"平均专注度: {daily_stats['avg_focus_score']}%")
        print(f"最高专注度: {daily_stats['max_focus_score']}%")
        print(f"最低专注度: {daily_stats['min_focus_score']}%")
        print(f"姿态提醒次数: {daily_stats['posture_alerts']}")
        print(f"  - 低头: {daily_stats['head_down_count']}")
        print(f"  - 趴桌: {daily_stats['laying_count']}")
        print(f"  - 东张西望: {daily_stats['look_around_count']}")
        print(f"  - 离座: {daily_stats['leave_seat_count']}")
        print(f"学习效率得分: {daily_stats['efficiency_score']}")
        print(f"健康得分: {daily_stats['health_score']}")
        print("✓ 每日统计计算成功")
    except Exception as e:
        print(f"✗ 每日统计计算失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试每周统计
    print("\n2. 测试每周统计")
    print("-" * 60)
    
    now = datetime.now()
    year = now.year
    week = now.isocalendar()[1]  # ISO周数
    
    try:
        weekly_stats = calculator.calculate_weekly_stats(user_id, year, week)
        print(f"年份: {weekly_stats['year']}")
        print(f"周数: {weekly_stats['week']}")
        print(f"时间范围: {weekly_stats['start_date']} 至 {weekly_stats['end_date']}")
        print(f"学习会话数: {weekly_stats['session_count']}")
        print(f"总学习时长: {weekly_stats['total_duration']}秒 ({weekly_stats['total_duration']/3600:.2f}小时)")
        print(f"平均专注度: {weekly_stats['avg_focus_score']}%")
        print(f"姿态提醒次数: {weekly_stats['total_posture_alerts']}")
        print(f"学习天数: {weekly_stats['study_days']}")
        print(f"学习效率得分: {weekly_stats['efficiency_score']}")
        print(f"健康得分: {weekly_stats['health_score']}")
        print("✓ 每周统计计算成功")
    except Exception as e:
        print(f"✗ 每周统计计算失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试每月统计
    print("\n3. 测试每月统计")
    print("-" * 60)
    
    year = now.year
    month = now.month
    
    try:
        monthly_stats = calculator.calculate_monthly_stats(user_id, year, month)
        print(f"年份: {monthly_stats['year']}")
        print(f"月份: {monthly_stats['month']}")
        print(f"时间范围: {monthly_stats['start_date']} 至 {monthly_stats['end_date']}")
        print(f"学习会话数: {monthly_stats['session_count']}")
        print(f"总学习时长: {monthly_stats['total_duration']}秒 ({monthly_stats['total_duration']/3600:.2f}小时)")
        print(f"平均专注度: {monthly_stats['avg_focus_score']}%")
        print(f"姿态提醒次数: {monthly_stats['total_posture_alerts']}")
        print(f"学习天数: {monthly_stats['study_days']}")
        print(f"学习效率得分: {monthly_stats['efficiency_score']}")
        print(f"健康得分: {monthly_stats['health_score']}")
        print("✓ 每月统计计算成功")
    except Exception as e:
        print(f"✗ 每月统计计算失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试时间分布
    print("\n4. 测试学习时间分布")
    print("-" * 60)
    
    start_date = (now - timedelta(days=7)).strftime('%Y-%m-%d')
    end_date = now.strftime('%Y-%m-%d')
    
    try:
        time_dist = calculator.get_time_distribution(user_id, start_date, end_date)
        print(f"时间范围: {start_date} 至 {end_date}")
        print("学习时间分布:")
        for item in time_dist:
            hour = item['hour']
            duration = item['total_duration']
            print(f"  {hour:02d}:00 - {duration}秒 ({duration/3600:.2f}小时)")
        print(f"✓ 时间分布查询成功 (共{len(time_dist)}个时段)")
    except Exception as e:
        print(f"✗ 时间分布查询失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试专注度趋势
    print("\n5. 测试专注度趋势")
    print("-" * 60)
    
    try:
        focus_trend = calculator.get_focus_trend(user_id, start_date, end_date)
        print(f"时间范围: {start_date} 至 {end_date}")
        print("专注度趋势:")
        for item in focus_trend:
            date = item['date']
            focus = item['avg_focus_score']
            print(f"  {date}: {focus:.2f}%")
        print(f"✓ 专注度趋势查询成功 (共{len(focus_trend)}天)")
    except Exception as e:
        print(f"✗ 专注度趋势查询失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)


if __name__ == "__main__":
    test_statistics_calculator()
