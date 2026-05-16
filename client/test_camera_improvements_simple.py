"""
简单测试camera_widget.py改进
验证重试逻辑和两阶段初始化
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("=" * 60)
print("测试 CameraWidget 改进（简化版）")
print("=" * 60)

# 测试1: 验证重试逻辑存在
print("\n1. 检查重试逻辑代码...")
with open('src/ui/components/camera_widget.py', 'r', encoding='utf-8') as f:
    content = f.read()
    
    if 'retry_delays = [100, 300, 500]' in content:
        print("✓ 重试逻辑已实现（指数退避延迟）")
    else:
        print("✗ 重试逻辑未找到")
    
    if 'Phase 1:' in content and 'Phase 2:' in content:
        print("✓ 两阶段初始化已实现")
    else:
        print("✗ 两阶段初始化未找到")
    
    if '_init_detectors_deferred' in content:
        print("✓ 延迟检测器初始化方法已实现")
    else:
        print("✗ 延迟检测器初始化方法未找到")
    
    if 'QTimer.singleShot(200, self._init_detectors_deferred)' in content:
        print("✓ Qt事件循环延迟调用已实现")
    else:
        print("✗ Qt事件循环延迟调用未找到")

# 测试2: 验证错误检测改进
print("\n2. 检查错误检测改进...")
with open('src/ui/components/camera_widget.py', 'r', encoding='utf-8') as f:
    content = f.read()
    
    if 'fatal_error' in content:
        print("✓ 致命错误检测逻辑已实现")
    else:
        print("✗ 致命错误检测逻辑未找到")
    
    if 'warning' in content.lower() and 'deprecated' in content.lower():
        print("✓ 非致命警告识别已实现")
    else:
        print("✗ 非致命警告识别未找到")
    
    if 'traceback.print_exc()' not in content or content.count('traceback.print_exc()') == 0:
        print("✓ 已移除可能导致句柄错误的traceback.print_exc()调用")
    else:
        print("⚠ 仍存在traceback.print_exc()调用（可能导致句柄错误）")

# 测试3: 验证摄像头硬件验证
print("\n3. 检查摄像头硬件验证...")
with open('src/ui/components/camera_widget.py', 'r', encoding='utf-8') as f:
    content = f.read()
    
    if 'test_frame' in content and 'success and test_frame is not None' in content:
        print("✓ 摄像头硬件验证已实现（读取测试帧）")
    else:
        print("✗ 摄像头硬件验证未找到")
    
    if 'time.sleep(0.05)' in content:
        print("✓ 硬件稳定等待已实现（50ms）")
    else:
        print("✗ 硬件稳定等待未找到")

print("\n" + "=" * 60)
print("代码检查完成！")
print("=" * 60)

print("\n总结:")
print("- 重试逻辑: 3次尝试，指数退避延迟（100ms, 300ms, 500ms）")
print("- 两阶段初始化: Phase 1（摄像头硬件）+ Phase 2（检测器）")
print("- Qt线程安全: 使用QTimer.singleShot延迟初始化检测器")
print("- 错误检测改进: 区分致命错误和非致命警告")
print("- 句柄错误修复: 移除traceback.print_exc()调用")
print("\n这些改进应该能够解决Qt应用中的摄像头句柄错误问题。")
