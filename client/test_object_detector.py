"""
测试ObjectDetector类
"""

import sys
import cv2
import numpy as np
from pathlib import Path

# 添加src目录到路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# 修复相对导入问题
import os
os.chdir(src_path)

from core.object_detector import ObjectDetector
from utils.config import Config


def test_model_loading():
    """测试模型加载"""
    print("=" * 60)
    print("测试1: 模型加载")
    print("=" * 60)
    
    try:
        # 确保目录存在
        Config.ensure_directories()
        
        # 检查模型文件是否存在
        if not Config.YOLO_MODEL_PATH.exists():
            print(f"⚠️  模型文件不存在: {Config.YOLO_MODEL_PATH}")
            print("   请先下载或训练YOLO模型")
            print("   可以使用YOLOv8预训练模型进行测试")
            return False
        
        # 初始化检测器
        detector = ObjectDetector()
        print(f"✓ 模型加载成功")
        print(f"  - 模型路径: {detector.model_path}")
        print(f"  - 使用设备: {detector.device}")
        print(f"  - 置信度阈值: {detector.confidence_threshold}")
        print(f"  - 启用类别: {detector.enabled_classes}")
        
        detector.close()
        return True
        
    except Exception as e:
        print(f"✗ 模型加载失败: {str(e)}")
        return False


def test_detection_with_sample_image():
    """测试使用示例图像进行检测"""
    print("\n" + "=" * 60)
    print("测试2: 示例图像检测")
    print("=" * 60)
    
    try:
        # 检查模型文件
        if not Config.YOLO_MODEL_PATH.exists():
            print("⚠️  跳过测试 - 模型文件不存在")
            return False
        
        # 初始化检测器
        detector = ObjectDetector()
        
        # 创建一个测试图像(纯色)
        test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        test_frame[:] = (100, 100, 100)  # 灰色背景
        
        print("正在检测测试图像...")
        result = detector.detect(test_frame)
        
        print(f"✓ 检测完成")
        print(f"  - 处理状态: {result['frame_processed']}")
        print(f"  - 推理时间: {result['inference_time']:.2f} ms")
        print(f"  - 检测到物体数量: {len(result['detections'])}")
        
        if result['detections']:
            print("\n  检测结果:")
            for i, det in enumerate(result['detections'], 1):
                print(f"    {i}. {det['class']} - 置信度: {det['confidence']:.2f} - 类别: {det['category']}")
        else:
            print("  (测试图像中未检测到物体,这是正常的)")
        
        detector.close()
        return True
        
    except Exception as e:
        print(f"✗ 检测失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_class_filtering():
    """测试类别过滤功能"""
    print("\n" + "=" * 60)
    print("测试3: 类别过滤")
    print("=" * 60)
    
    try:
        if not Config.YOLO_MODEL_PATH.exists():
            print("⚠️  跳过测试 - 模型文件不存在")
            return False
        
        detector = ObjectDetector()
        
        # 测试禁用类别
        print("禁用干扰物类别...")
        detector.disable_classes(['phone', 'toy'])
        print(f"✓ 当前启用类别: {detector.enabled_classes}")
        
        # 测试重新启用
        print("\n重新启用phone类别...")
        detector.enable_classes(['phone'])
        print(f"✓ 当前启用类别: {detector.enabled_classes}")
        
        # 测试无效类别
        print("\n测试无效类别...")
        try:
            detector.enable_classes(['invalid_class'])
            print("✗ 应该抛出ValueError")
            return False
        except ValueError as e:
            print(f"✓ 正确抛出ValueError: {str(e)}")
        
        detector.close()
        return True
        
    except Exception as e:
        print(f"✗ 类别过滤测试失败: {str(e)}")
        return False


def test_confidence_threshold():
    """测试置信度阈值设置"""
    print("\n" + "=" * 60)
    print("测试4: 置信度阈值")
    print("=" * 60)
    
    try:
        if not Config.YOLO_MODEL_PATH.exists():
            print("⚠️  跳过测试 - 模型文件不存在")
            return False
        
        detector = ObjectDetector()
        
        # 测试有效阈值
        print("设置置信度阈值为0.7...")
        detector.set_confidence_threshold(0.7)
        print(f"✓ 当前阈值: {detector.confidence_threshold}")
        
        # 测试无效阈值
        print("\n测试无效阈值...")
        try:
            detector.set_confidence_threshold(1.5)
            print("✗ 应该抛出ValueError")
            return False
        except ValueError as e:
            print(f"✓ 正确抛出ValueError: {str(e)}")
        
        detector.close()
        return True
        
    except Exception as e:
        print(f"✗ 置信度阈值测试失败: {str(e)}")
        return False


def test_gpu_detection():
    """测试GPU检测"""
    print("\n" + "=" * 60)
    print("测试5: GPU检测")
    print("=" * 60)
    
    try:
        import torch
        
        print(f"PyTorch版本: {torch.__version__}")
        print(f"CUDA可用: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            print(f"CUDA版本: {torch.version.cuda}")
            print(f"GPU数量: {torch.cuda.device_count()}")
            print(f"GPU名称: {torch.cuda.get_device_name(0)}")
            print("✓ GPU检测成功")
        else:
            print("⚠️  CUDA不可用,将使用CPU")
        
        return True
        
    except Exception as e:
        print(f"✗ GPU检测失败: {str(e)}")
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("ObjectDetector 测试套件")
    print("=" * 60)
    
    tests = [
        ("GPU检测", test_gpu_detection),
        ("模型加载", test_model_loading),
        ("示例图像检测", test_detection_with_sample_image),
        ("类别过滤", test_class_filtering),
        ("置信度阈值", test_confidence_threshold),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ 测试 '{name}' 出现异常: {str(e)}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # 打印总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{status} - {name}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过!")
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")


if __name__ == "__main__":
    main()
