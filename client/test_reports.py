"""
测试报告生成器
"""

import sys
import os
from datetime import datetime, timedelta

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from analysis.report_generator import ReportGenerator
from analysis.statistics_calculator import StatisticsCalculator
from analysis.chart_generator import ChartGenerator


def test_daily_report():
    """测试每日报告生成"""
    print("\n=== 测试每日报告生成 ===")
    
    try:
        # 准备用户信息
        user_info = {
            'username': 'test_user',
            'real_name': '测试学生'
        }
        
        # 准备统计数据
        date = datetime.now().strftime('%Y-%m-%d')
        stats = {
            'date': date,
            'total_duration': 9000,  # 2.5小时
            'avg_focus_score': 82.5,
            'efficiency_score': 78.3,
            'health_score': 85.0,
            'posture_alerts': 4,
            'session_count': 3
        }
        
        # 生成测试图表
        chart_gen = ChartGenerator()
        
        # 专注度趋势数据
        focus_data = []
        base_date = datetime.now() - timedelta(days=6)
        for i in range(7):
            d = (base_date + timedelta(days=i)).strftime('%Y-%m-%d')
            focus_data.append({
                'date': d,
                'avg_focus_score': 70 + i * 2
            })
        
        focus_chart = chart_gen.generate_focus_trend_chart(focus_data, "最近7天专注度趋势")
        
        # 时间分布数据
        time_data = [
            {'hour': 8, 'total_duration': 1800},
            {'hour': 9, 'total_duration': 3600},
            {'hour': 14, 'total_duration': 2700},
            {'hour': 15, 'total_duration': 3600},
        ]
        time_chart = chart_gen.generate_time_heatmap(time_data, "今日学习时间分布")
        
        charts = {
            'focus_trend': focus_chart,
            'time_distribution': time_chart
        }
        
        # 生成报告
        report_gen = ReportGenerator()
        report_path = report_gen.generate_daily_report(user_info, stats, charts)
        
        print(f"✓ 每日报告生成成功: {report_path}")
        
        # 检查文件是否存在
        if os.path.exists(report_path):
            file_size = os.path.getsize(report_path)
            print(f"  文件大小: {file_size} 字节")
            return True
        else:
            print("✗ 报告文件不存在")
            return False
            
    except Exception as e:
        print(f"✗ 每日报告生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_weekly_report():
    """测试每周报告生成"""
    print("\n=== 测试每周报告生成 ===")
    
    try:
        # 准备用户信息
        user_info = {
            'username': 'test_user',
            'real_name': '测试学生'
        }
        
        # 准备周统计数据
        stats = {
            'year': 2026,
            'week': 1,
            'start_date': '2025-12-29',
            'end_date': '2026-01-04',
            'total_duration': 50400,  # 14小时
            'avg_focus_score': 78.5,
            'efficiency_score': 75.0,
            'health_score': 82.0,
            'total_posture_alerts': 25,
            'study_days': 5,
            'session_count': 15
        }
        
        # 准备每日统计数据
        daily_stats = []
        base_date = datetime.strptime(stats['start_date'], '%Y-%m-%d')
        for i in range(7):
            date = (base_date + timedelta(days=i)).strftime('%Y-%m-%d')
            daily_stats.append({
                'date': date,
                'total_duration': 7200 if i < 5 else 0,
                'avg_focus_score': 75 + i * 2,
                'efficiency_score': 70 + i * 2
            })
        
        # 生成测试图表
        chart_gen = ChartGenerator()
        
        # 专注度趋势
        focus_data = [{'date': d['date'], 'avg_focus_score': d['avg_focus_score']} 
                     for d in daily_stats if d['total_duration'] > 0]
        focus_chart = chart_gen.generate_focus_trend_chart(focus_data, "本周专注度趋势")
        
        # 学习时长
        duration_data = [{'date': d['date'], 'total_duration': d['total_duration']} 
                        for d in daily_stats]
        duration_chart = chart_gen.generate_duration_bar_chart(duration_data, "本周学习时长")
        
        charts = {
            'focus_trend': focus_chart,
            'duration_bar': duration_chart
        }
        
        # 生成报告
        report_gen = ReportGenerator()
        report_path = report_gen.generate_weekly_report(user_info, stats, daily_stats, charts)
        
        print(f"✓ 每周报告生成成功: {report_path}")
        
        # 检查文件是否存在
        if os.path.exists(report_path):
            file_size = os.path.getsize(report_path)
            print(f"  文件大小: {file_size} 字节")
            return True
        else:
            print("✗ 报告文件不存在")
            return False
            
    except Exception as e:
        print(f"✗ 每周报告生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_monthly_report():
    """测试每月报告生成"""
    print("\n=== 测试每月报告生成 ===")
    
    try:
        # 准备用户信息
        user_info = {
            'username': 'test_user',
            'real_name': '测试学生'
        }
        
        # 准备月统计数据
        stats = {
            'year': 2026,
            'month': 1,
            'start_date': '2026-01-01',
            'end_date': '2026-01-31',
            'total_duration': 216000,  # 60小时
            'avg_focus_score': 80.0,
            'efficiency_score': 77.5,
            'health_score': 83.0,
            'total_posture_alerts': 100,
            'study_days': 20,
            'session_count': 60
        }
        
        # 准备每周统计数据
        weekly_stats = []
        for week in range(1, 5):
            weekly_stats.append({
                'week': week,
                'total_duration': 54000,
                'avg_focus_score': 78 + week,
                'efficiency_score': 75 + week
            })
        
        # 生成测试图表
        chart_gen = ChartGenerator()
        
        # 雷达图
        radar_data = {
            '专注度': 80,
            '学习时长': 75,
            '姿态质量': 82,
            '持续性': 78,
            '健康状况': 83
        }
        radar_chart = chart_gen.generate_radar_chart(radar_data, "本月学习质量评估")
        
        charts = {
            'radar': radar_chart
        }
        
        # 生成报告
        report_gen = ReportGenerator()
        report_path = report_gen.generate_monthly_report(user_info, stats, weekly_stats, charts)
        
        print(f"✓ 每月报告生成成功: {report_path}")
        
        # 检查文件是否存在
        if os.path.exists(report_path):
            file_size = os.path.getsize(report_path)
            print(f"  文件大小: {file_size} 字节")
            return True
        else:
            print("✗ 报告文件不存在")
            return False
            
    except Exception as e:
        print(f"✗ 每月报告生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_real_data():
    """使用真实数据测试报告生成"""
    print("\n=== 使用真实数据测试 ===")
    
    try:
        # 创建计算器和生成器
        calculator = StatisticsCalculator()
        chart_gen = ChartGenerator()
        report_gen = ReportGenerator()
        
        # 获取今天的统计数据
        today = datetime.now().strftime('%Y-%m-%d')
        stats = calculator.calculate_daily_stats(1, today)
        
        if stats['session_count'] > 0:
            print(f"获取到今日统计数据: {stats['session_count']}个会话")
            
            # 生成图表
            end_date = today
            start_date = (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d')
            
            focus_trend = calculator.get_focus_trend(1, start_date, end_date)
            time_dist = calculator.get_time_distribution(1, start_date, end_date)
            
            charts = {}
            if focus_trend:
                charts['focus_trend'] = chart_gen.generate_focus_trend_chart(
                    focus_trend, "最近7天专注度趋势")
            if time_dist:
                charts['time_distribution'] = chart_gen.generate_time_heatmap(
                    time_dist, "最近7天学习时间分布")
            
            # 生成报告
            user_info = {'username': 'user1', 'real_name': '测试用户'}
            report_path = report_gen.generate_daily_report(user_info, stats, charts)
            
            print(f"✓ 真实数据报告生成成功: {report_path}")
            return True
        else:
            print("⚠ 今日没有学习数据，跳过真实数据测试")
            return True
            
    except Exception as e:
        print(f"✗ 真实数据测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("报告生成器测试")
    print("=" * 60)
    
    results = []
    
    # 运行所有测试
    results.append(("每日报告", test_daily_report()))
    results.append(("每周报告", test_weekly_report()))
    results.append(("每月报告", test_monthly_report()))
    results.append(("真实数据测试", test_with_real_data()))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！")
        print("\n提示: 可以在浏览器中打开生成的HTML报告查看效果")
        return 0
    else:
        print(f"\n⚠ {total - passed} 个测试失败")
        return 1


if __name__ == '__main__':
    exit(main())
