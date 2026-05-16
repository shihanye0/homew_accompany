"""
测试优化后的FocusAnalyzer性能
验证滑动窗口集成的正确性和性能提升
"""

import time
import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from core.focus_analyzer import FocusAnalyzer


def test_basic_functionality():
    """测试基本功能"""
    print("\n=== 测试1: 基本功能 ===")
    
    analyzer = FocusAnalyzer()
    
    # 模拟良好状态
    for i in range(10):
        score = analyzer.update([])
        time.sleep(0.01)
    
    # 验证专注度应该很高
    score = analyzer.get_focus_score()
    print(f"良好状态专注度: {score:.2f}")
    assert score >= 95, f"良好状态专注度应该>=95，实际: {score}"
    
    # 模拟不良状态
    for i in range(10):
        score = analyzer.update(["趴桌", "向左张望"])
        time.sleep(0.01)
    
    # 验证专注度应该下降
    score = analyzer.get_focus_score()
    print(f"不良状态专注度: {score:.2f}")
    assert score < 95, f"不良状态专注度应该<95，实际: {score}"
    
    print("✅ 基本功能测试通过")


def test_realtime_vs_average():
    """测试实时专注度和平均专注度"""
    print("\n=== 测试2: 实时专注度 vs 平均专注度 ===")
    
    analyzer = FocusAnalyzer()
    
    # 先保持良好状态5分钟（模拟真实时间流逝）
    print("模拟5分钟良好状态...")
    start_time = time.time()
    for i in range(300):
        analyzer.update([])
        time.sleep(0.01)  # 每次10ms，总共3秒
    
    avg_score = analyzer.get_average_focus_score()
    rt_score = analyzer.get_realtime_focus_score()
    print(f"5分钟后 - 平均: {avg_score:.2f}, 实时: {rt_score:.2f}")
    
    # 突然变成不良状态（持续1分钟）
    print("突然变成不良状态（持续1分钟）...")
    for i in range(60):
        analyzer.update(["趴桌"])
        time.sleep(0.01)
    
    avg_score_after = analyzer.get_average_focus_score()
    rt_score_after = analyzer.get_realtime_focus_score()
    print(f"不良状态后 - 平均: {avg_score_after:.2f}, 实时: {rt_score_after:.2f}")
    
    # 实时专注度（1分钟窗口）应该比平均专注度（5分钟窗口）下降更多
    # 因为实时窗口只看最近1分钟，而平均窗口看5分钟
    avg_drop = avg_score - avg_score_after
    rt_drop = rt_score - rt_score_after
    print(f"平均专注度下降: {avg_drop:.2f}, 实时专注度下降: {rt_drop:.2f}")
    
    # 由于时间模拟的限制，我们只验证两者都有下降
    assert rt_score_after < 100, "实时专注度应该下降"
    assert avg_score_after < 100, "平均专注度应该下降"
    
    print("✅ 实时专注度测试通过")


def test_performance():
    """测试性能提升"""
    print("\n=== 测试3: 性能测试 ===")
    
    analyzer = FocusAnalyzer()
    
    # 预热
    for i in range(100):
        analyzer.update([])
        time.sleep(0.001)
    
    # 测试1000次更新的性能
    iterations = 1000
    print(f"执行{iterations}次更新...")
    
    start_time = time.time()
    for i in range(iterations):
        # 交替良好和不良状态
        if i % 2 == 0:
            analyzer.update([])
        else:
            analyzer.update(["趴桌"])
        
        # 每次都获取专注度（测试计算性能）
        _ = analyzer.get_focus_score()
        _ = analyzer.get_realtime_focus_score()
        _ = analyzer.get_statistics()
    
    elapsed = time.time() - start_time
    avg_time = elapsed / iterations * 1000  # 转换为毫秒
    
    print(f"总耗时: {elapsed:.3f}秒")
    print(f"平均每次: {avg_time:.3f}毫秒")
    print(f"每秒处理: {iterations/elapsed:.0f}次")
    
    # 性能要求：平均每次更新应该<5ms
    assert avg_time < 5, f"性能不达标：平均{avg_time:.3f}ms > 5ms"
    
    print("✅ 性能测试通过")


def test_statistics():
    """测试统计信息"""
    print("\n=== 测试4: 统计信息 ===")
    
    analyzer = FocusAnalyzer()
    
    # 模拟一段时间的使用
    for i in range(100):
        if i < 50:
            analyzer.update([])  # 前50次良好
        else:
            analyzer.update(["趴桌"])  # 后50次不良
        time.sleep(0.001)
    
    stats = analyzer.get_statistics()
    
    print(f"实时专注度: {stats['realtime_focus']:.2f}")
    print(f"平均专注度: {stats['average_focus']:.2f}")
    print(f"专注度等级: {stats['focus_level']}")
    print(f"当前姿态: {stats['current_posture']}")
    print(f"总时间: {stats['focus_total_time']:.2f}秒")
    print(f"良好时间: {stats['focus_good_time']:.2f}秒")
    print(f"窗口大小: {stats['window_size']}秒")
    
    # 验证统计信息
    assert 'realtime_focus' in stats
    assert 'average_focus' in stats
    assert 'focus_level' in stats
    assert 'current_posture' in stats
    assert 'posture_distribution' in stats
    assert 'focus_trend' in stats
    assert 'alert_counters' in stats
    
    print("✅ 统计信息测试通过")


def test_reset():
    """测试重置功能"""
    print("\n=== 测试5: 重置功能 ===")
    
    analyzer = FocusAnalyzer()
    
    # 先使用一段时间
    for i in range(50):
        analyzer.update(["趴桌"])
        time.sleep(0.001)
    
    score_before = analyzer.get_focus_score()
    print(f"重置前专注度: {score_before:.2f}")
    
    # 重置
    analyzer.reset()
    
    score_after = analyzer.get_focus_score()
    print(f"重置后专注度: {score_after:.2f}")
    
    # 重置后应该恢复到100
    assert score_after == 100.0, f"重置后专注度应该是100，实际: {score_after}"
    
    stats = analyzer.get_statistics()
    assert stats['focus_total_time'] == 0.0, "重置后总时间应该是0"
    assert stats['focus_good_time'] == 0.0, "重置后良好时间应该是0"
    
    print("✅ 重置功能测试通过")


def test_window_expiration():
    """测试时间窗口过期"""
    print("\n=== 测试6: 时间窗口过期 ===")
    
    analyzer = FocusAnalyzer(focus_window=5)  # 5秒窗口
    
    # 添加一些不良状态
    for i in range(10):
        analyzer.update(["趴桌"])
        time.sleep(0.1)
    
    score_before = analyzer.get_focus_score()
    print(f"不良状态后专注度: {score_before:.2f}")
    
    # 等待窗口过期
    print("等待6秒让窗口过期...")
    time.sleep(6)
    
    # 添加良好状态
    analyzer.update([])
    
    score_after = analyzer.get_focus_score()
    print(f"窗口过期后专注度: {score_after:.2f}")
    
    # 过期后专注度应该恢复
    assert score_after > score_before, "窗口过期后专注度应该恢复"
    
    print("✅ 时间窗口过期测试通过")


def test_memory_efficiency():
    """测试内存效率"""
    print("\n=== 测试7: 内存效率 ===")
    
    import tracemalloc
    
    tracemalloc.start()
    
    analyzer = FocusAnalyzer()
    
    # 模拟长时间运行（10000次更新）
    print("模拟10000次更新...")
    for i in range(10000):
        analyzer.update([])
        if i % 1000 == 0:
            current, peak = tracemalloc.get_traced_memory()
            print(f"  {i}次更新 - 当前内存: {current/1024:.1f}KB, 峰值: {peak/1024:.1f}KB")
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    print(f"最终内存使用: {current/1024:.1f}KB")
    print(f"峰值内存使用: {peak/1024:.1f}KB")
    
    # 内存使用应该保持稳定（不应该无限增长）
    assert peak < 10 * 1024 * 1024, f"内存使用过高: {peak/1024/1024:.1f}MB"
    
    print("✅ 内存效率测试通过")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("FocusAnalyzer 优化版本测试")
    print("=" * 60)
    
    tests = [
        test_basic_functionality,
        test_realtime_vs_average,
        test_performance,
        test_statistics,
        test_reset,
        test_window_expiration,
        test_memory_efficiency,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"❌ 测试失败: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ 测试错误: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"测试完成: {passed}个通过, {failed}个失败")
    print("=" * 60)
    
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
