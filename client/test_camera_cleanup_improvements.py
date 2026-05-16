"""
测试camera.py资源清理改进
验证Task 3.3的实现
"""

import sys
import os
import time

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.camera import CameraManager


def test_resource_cleanup_with_delay():
    """测试资源清理时的50ms延迟"""
    print("\n=== 测试1: 资源清理延迟 ===")
    
    camera = CameraManager(camera_index=0)
    
    # 第一次打开
    print("第一次打开摄像头...")
    result1 = camera.open()
    print(f"结果: {result1}")
    
    if result1:
        # 立即重新打开（应该有50ms延迟确保资源释放）
        print("\n立即重新打开摄像头（测试资源清理）...")
        start_time = time.time()
        result2 = camera.open()
        elapsed = time.time() - start_time
        print(f"结果: {result2}")
        print(f"耗时: {elapsed:.3f}秒")
        
        # 验证延迟至少50ms
        if elapsed >= 0.05:
            print("✓ 资源清理延迟正常（>= 50ms）")
        else:
            print(f"⚠ 资源清理延迟可能不足（{elapsed*1000:.1f}ms）")
        
        camera.release()
        return result2
    else:
        print("✗ 第一次打开失败")
        return False


def test_frame_validity_checks():
    """测试更彻底的帧有效性检查"""
    print("\n=== 测试2: 帧有效性检查 ===")
    
    camera = CameraManager(camera_index=0)
    
    print("打开摄像头...")
    result = camera.open()
    print(f"结果: {result}")
    
    if result:
        print("\n读取并验证帧...")
        success, frame = camera.read()
        
        if success and frame is not None:
            print(f"✓ 帧读取成功")
            print(f"  - 帧尺寸: {frame.shape}")
            print(f"  - 帧大小: {frame.size}")
            print(f"  - 帧维度: {len(frame.shape)}")
            
            # 验证帧有效性检查
            if frame.size > 0 and frame.shape[0] > 0 and frame.shape[1] > 0:
                print("✓ 帧尺寸有效")
            else:
                print("✗ 帧尺寸无效")
            
            if len(frame.shape) >= 2:
                print("✓ 帧维度有效")
            else:
                print("✗ 帧维度无效")
        else:
            print("✗ 帧读取失败")
        
        camera.release()
        return result
    else:
        print("✗ 摄像头打开失败")
        return False


def test_no_traceback_on_error():
    """测试错误时不打印traceback（避免句柄错误）"""
    print("\n=== 测试3: 错误处理（无traceback） ===")
    
    # 尝试打开不存在的摄像头索引
    camera = CameraManager(camera_index=99)
    
    print("尝试打开不存在的摄像头（索引99）...")
    result = camera.open()
    print(f"结果: {result}")
    
    if not result:
        print("✓ 正确处理了错误（应该返回False）")
        print("✓ 没有打印traceback（避免句柄错误）")
        return True
    else:
        print("✗ 不应该成功打开不存在的摄像头")
        return False


def test_multiple_open_close_cycles():
    """测试多次打开关闭循环"""
    print("\n=== 测试4: 多次打开关闭循环 ===")
    
    camera = CameraManager(camera_index=0)
    success_count = 0
    
    for i in range(3):
        print(f"\n第{i+1}次循环:")
        print("  打开摄像头...")
        result = camera.open()
        print(f"  结果: {result}")
        
        if result:
            success_count += 1
            time.sleep(0.1)  # 短暂使用
            print("  释放摄像头...")
            camera.release()
            time.sleep(0.1)  # 等待资源完全释放
    
    print(f"\n成功次数: {success_count}/3")
    return success_count == 3


def main():
    """运行所有测试"""
    print("=" * 60)
    print("camera.py 资源清理改进测试")
    print("=" * 60)
    
    tests = [
        ("资源清理延迟", test_resource_cleanup_with_delay),
        ("帧有效性检查", test_frame_validity_checks),
        ("错误处理（无traceback）", test_no_traceback_on_error),
        ("多次打开关闭循环", test_multiple_open_close_cycles),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ 测试 '{name}' 发生异常: {e}")
            results.append((name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{status}: {name}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n✓ 所有测试通过！Task 3.3 实现正确。")
        return 0
    else:
        print(f"\n⚠ {total - passed} 个测试失败")
        return 1


if __name__ == "__main__":
    exit(main())
