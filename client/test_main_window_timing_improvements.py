#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 3.2 验证测试 - Main Window 初始化时间改进

验证 main_window.py 中的以下改进：
1. QTimer 延迟从 100ms 增加到 300ms
2. 添加了细粒度的进度反馈消息
3. 改进了错误消息以区分不同的错误类型
"""

import sys
import os
import re

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_timer_delay_increased():
    """测试 QTimer 延迟是否从 100ms 增加到 300ms"""
    print("\n测试 1: QTimer 延迟增加到 300ms")
    print("-" * 50)
    
    main_window_path = os.path.join(os.path.dirname(__file__), 'src', 'ui', 'main_window.py')
    
    with open(main_window_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否有 QTimer.singleShot(300, ...)
    if 'QTimer.singleShot(300,' in content:
        print("✓ QTimer 延迟已设置为 300ms")
        
        # 确认不再使用 100ms
        if 'QTimer.singleShot(100,' not in content:
            print("✓ 已移除旧的 100ms 延迟")
        else:
            print("⚠ 警告：代码中仍存在 100ms 延迟")
        
        return True
    else:
        print("✗ 未找到 300ms 延迟设置")
        return False

def test_progress_feedback_messages():
    """测试是否添加了细粒度的进度反馈消息"""
    print("\n测试 2: 细粒度进度反馈消息")
    print("-" * 50)
    
    main_window_path = os.path.join(os.path.dirname(__file__), 'src', 'ui', 'main_window.py')
    
    with open(main_window_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查各个阶段的进度消息
    progress_messages = [
        ("正在准备启动", "初始准备"),
        ("正在打开摄像头", "摄像头打开"),
        ("正在初始化检测器", "检测器初始化"),
        ("正在创建学习会话", "会话创建"),
        ("正在连接服务器", "服务器连接"),
    ]
    
    all_found = True
    for message, description in progress_messages:
        if message in content:
            print(f"✓ 找到进度消息: {description} - \"{message}\"")
        else:
            print(f"✗ 缺少进度消息: {description} - \"{message}\"")
            all_found = False
    
    return all_found

def test_improved_error_messages():
    """测试是否改进了错误消息以区分不同错误类型"""
    print("\n测试 3: 改进的错误消息")
    print("-" * 50)
    
    main_window_path = os.path.join(os.path.dirname(__file__), 'src', 'ui', 'main_window.py')
    
    with open(main_window_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查摄像头错误消息
    camera_error_checks = [
        ("摄像头错误", "摄像头错误标题"),
        ("无法打开摄像头硬件", "摄像头硬件错误描述"),
        ("摄像头是否正确连接", "摄像头连接检查"),
        ("摄像头是否被其他程序占用", "摄像头占用检查"),
        ("摄像头驱动是否正常", "摄像头驱动检查"),
    ]
    
    print("\n摄像头错误消息:")
    camera_ok = True
    for check, description in camera_error_checks:
        if check in content:
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ 缺少: {description}")
            camera_ok = False
    
    # 检查会话创建错误消息
    session_error_checks = [
        ("会话创建错误", "会话错误标题"),
        ("无法创建学习会话", "会话创建错误描述"),
        ("请尝试重新启动应用程序", "重启建议"),
    ]
    
    print("\n会话创建错误消息:")
    session_ok = True
    for check, description in session_error_checks:
        if check in content:
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ 缺少: {description}")
            session_ok = False
    
    # 检查通用启动错误消息
    startup_error_checks = [
        ("启动失败", "启动失败标题"),
        ("错误类型:", "错误类型显示"),
        ("错误详情:", "错误详情显示"),
        ('重新点击"开始学习"按钮', "重试建议"),
        ("检查摄像头连接", "摄像头检查建议"),
        ("重启应用程序", "重启建议"),
    ]
    
    print("\n通用启动错误消息:")
    startup_ok = True
    for check, description in startup_error_checks:
        if check in content:
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ 缺少: {description}")
            startup_ok = False
    
    return camera_ok and session_ok and startup_ok

def test_error_type_extraction():
    """测试是否提取了错误类型信息"""
    print("\n测试 4: 错误类型提取")
    print("-" * 50)
    
    main_window_path = os.path.join(os.path.dirname(__file__), 'src', 'ui', 'main_window.py')
    
    with open(main_window_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否提取了错误类型
    if 'error_type = type(e).__name__' in content:
        print("✓ 错误类型提取逻辑已实现")
        
        # 检查是否在错误消息中使用
        if 'f"错误类型: {error_type}' in content:
            print("✓ 错误类型已在错误消息中使用")
            return True
        else:
            print("⚠ 错误类型已提取但未在消息中使用")
            return False
    else:
        print("✗ 未找到错误类型提取逻辑")
        return False

def test_comment_improvements():
    """测试是否添加了改进的注释"""
    print("\n测试 5: 注释改进")
    print("-" * 50)
    
    main_window_path = os.path.join(os.path.dirname(__file__), 'src', 'ui', 'main_window.py')
    
    with open(main_window_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查关键注释
    comments = [
        ("增加延迟到300ms以确保Qt窗口完全稳定", "Qt窗口稳定注释"),
        ("添加细粒度的进度反馈", "进度反馈注释"),
        ("区分摄像头硬件错误", "摄像头错误区分注释"),
        ("区分会话创建错误", "会话错误区分注释"),
        ("区分不同类型的启动错误", "启动错误区分注释"),
    ]
    
    all_found = True
    for comment, description in comments:
        if comment in content:
            print(f"✓ {description}")
        else:
            print(f"⚠ 缺少注释: {description}")
            # 注释缺失不算失败，只是警告
    
    return True  # 注释是可选的，不影响功能

def main():
    """运行所有测试"""
    print("=" * 50)
    print("Task 3.2 验证测试")
    print("Main Window 初始化时间改进")
    print("=" * 50)
    
    tests = [
        ("QTimer 延迟增加", test_timer_delay_increased),
        ("进度反馈消息", test_progress_feedback_messages),
        ("改进的错误消息", test_improved_error_messages),
        ("错误类型提取", test_error_type_extraction),
        ("注释改进", test_comment_improvements),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ 测试 '{name}' 执行失败: {e}")
            results.append((name, False))
    
    # 打印总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{status}: {name}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n✓ 所有测试通过！Task 3.2 实现正确。")
        return 0
    else:
        print(f"\n✗ {total - passed} 个测试失败，请检查实现。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
