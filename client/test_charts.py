"""
测试图表生成器
"""

import sys
import os
from datetime import datetime, timedelta

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from analysis.chart_generator import ChartGenerator
from analysis.statistics_calculator import StatisticsCalculator


def test_focus_trend_chart():
    """测试专注度趋势图"""
    print("\n=== 测试专注度趋势图 ===")
    
    # 准备测试数据
    data = []
    base_date = datetime.now() - timedelta(days=6)
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime('%Y-%m-%d')
        data.append({
            'date': date,
            'avg_focus_score': 70 + i * 3  # 递增趋势
        })
    
    # 生成图表
    generator = ChartGenerator()
    try:
        filepath = generator.generate_focus_trend_chart(data)
        print(f"✓ 专注度趋势图生成成功: {filepath}")
        return True
    except Exception as e:
        print(f"✗ 专注度趋势图生成失败: {e}")
        return False


def test_duration_bar_chart():
    """测试学习时长柱状图"""
    print("\n=== 测试学习时长柱状图 ===")
    
    # 准备测试数据
    data = []
    base_date = datetime.now() - timedelta(days=6)
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime('%Y-%m-%d')
        data.append({
            'date': date,
            'total_duration': 7200 + i * 1800  # 2-5小时
        })
    
    # 生成图表
    generator = ChartGenerator()
    try:
        filepath = generator.generate_duration_bar_chart(data)
        print(f"✓ 学习时长柱状图生成成功: {filepath}")
        return True
    except Exception as e:
        print(f"✗ 学习时长柱状图生成失败: {e}")
        return False


def test_posture_pie_chart():
    """测试姿态分布饼图"""
    print("\n=== 测试姿态分布饼图 ===")
    
    # 准备测试数据
    data = {
        '低头': 15,
        '趴桌': 8,
        '东张西望': 12,
        '离座': 5
    }
    
    # 生成图表
    generator = ChartGenerator()
    try:
        filepath = generator.generate_posture_pie_chart(data)
        print(f"✓ 姿态分布饼图生成成功: {filepath}")
        return True
    except Exception as e:
        print(f"✗ 姿态分布饼图生成失败: {e}")
        return False


def test_time_heatmap():
    """测试学习时间热力图"""
    print("\n=== 测试学习时间热力图 ===")
    
    # 准备测试数据（模拟一天的学习时间分布）
    data = [
        {'hour': 8, 'total_duration': 1800},   # 8:00 - 0.5小时
        {'hour': 9, 'total_duration': 3600},   # 9:00 - 1小时
        {'hour': 10, 'total_duration': 3600},  # 10:00 - 1小时
        {'hour': 14, 'total_duration': 2700},  # 14:00 - 0.75小时
        {'hour': 15, 'total_duration': 3600},  # 15:00 - 1小时
        {'hour': 16, 'total_duration': 3600},  # 16:00 - 1小时
        {'hour': 19, 'total_duration': 1800},  # 19:00 - 0.5小时
        {'hour': 20, 'total_duration': 3600},  # 20:00 - 1小时
    ]
    
    # 生成图表
    generator = ChartGenerator()
    try:
        filepath = generator.generate_time_heatmap(data)
        print(f"✓ 学习时间热力图生成成功: {filepath}")
        return True
    except Exception as e:
        print(f"✗ 学习时间热力图生成失败: {e}")
        return False


def test_radar_chart():
    """测试多维度雷达图"""
    print("\n=== 测试多维度雷达图 ===")
    
    # 准备测试数据
    data = {
        '专注度': 85,
        '学习时长': 75,
        '姿态质量': 80,
        '持续性': 70,
        '健康状况': 90
    }
    
    # 生成图表
    generator = ChartGenerator()
    try:
        filepath = generator.generate_radar_chart(data)
        print(f"✓ 多维度雷达图生成成功: {filepath}")
        return True
    except Exception as e:
        print(f"✗ 多维度雷达图生成失败: {e}")
        return False


def test_combined_chart():
    """测试组合图表"""
    print("\n=== 测试组合图表 ===")
    
    # 准备测试数据
    focus_data = []
    duration_data = []
    base_date = datetime.now() - timedelta(days=6)
    
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime('%Y-%m-%d')
        focus_data.append({
            'date': date,
            'avg_focus_score': 70 + i * 3
        })
        duration_data.append({
            'date': date,
            'total_duration': 7200 + i * 1800
        })
    
    # 生成图表
    generator = ChartGenerator()
    try:
        filepath = generator.generate_combined_chart(focus_data, duration_data)
        print(f"✓ 组合图表生成成功: {filepath}")
        return True
    except Exception as e:
        print(f"✗ 组合图表生成失败: {e}")
        return False


def test_with_real_data():
    """使用真实数据测试图表生成"""
    print("\n=== 使用真实数据测试 ===")
    
    try:
        # 创建统计计算器
        calculator = StatisticsCalculator()
        
        # 获取最近7天的专注度趋势
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d')
        
        focus_trend = calculator.get_focus_trend(1, start_date, end_date)
        
        if focus_trend:
            print(f"获取到 {len(focus_trend)} 天的专注度数据")
            
            # 生成专注度趋势图
            generator = ChartGenerator()
            filepath = generator.generate_focus_trend_chart(focus_trend, "最近7天专注度趋势")
            print(f"✓ 真实数据专注度趋势图生成成功: {filepath}")
            
            # 获取时间分布
            time_dist = calculator.get_time_distribution(1, start_date, end_date)
            if time_dist:
                print(f"获取到 {len(time_dist)} 个时段的学习数据")
                filepath = generator.generate_time_heatmap(time_dist, "最近7天学习时间分布")
                print(f"✓ 真实数据时间热力图生成成功: {filepath}")
            
            return True
        else:
            print("⚠ 没有找到真实数据，跳过真实数据测试")
            return True
            
    except Exception as e:
        print(f"✗ 真实数据测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("图表生成器测试")
    print("=" * 60)
    
    results = []
    
    # 运行所有测试
    results.append(("专注度趋势图", test_focus_trend_chart()))
    results.append(("学习时长柱状图", test_duration_bar_chart()))
    results.append(("姿态分布饼图", test_posture_pie_chart()))
    results.append(("学习时间热力图", test_time_heatmap()))
    results.append(("多维度雷达图", test_radar_chart()))
    results.append(("组合图表", test_combined_chart()))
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
        return 0
    else:
        print(f"\n⚠ {total - passed} 个测试失败")
        return 1


if __name__ == '__main__':
    exit(main())
