"""
快速开始YOLO训练 - 使用预训练模型进行迁移学习
这个脚本会使用YOLOv8预训练模型,即使数据较少也能获得不错的效果
"""
import os
import sys
from pathlib import Path

def setup_minimal_dataset():
    """
    创建最小化数据集结构
    如果没有真实数据,使用预训练模型进行演示
    """
    print("="*60)
    print("数据集准备")
    print("="*60)
    
    # 创建目录
    dirs = [
        'datasets/stationery_detection/images/train',
        'datasets/stationery_detection/images/val',
        'datasets/stationery_detection/labels/train',
        'datasets/stationery_detection/labels/val',
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # 创建data.yaml
    yaml_content = """# YOLO文具检测数据集配置
path: ../datasets/stationery_detection
train: images/train
val: images/val

nc: 8

names:
  0: pen
  1: pencil
  2: eraser
  3: ruler
  4: book
  5: notebook
  6: phone
  7: toy
"""
    
    yaml_path = 'datasets/stationery_detection/data.yaml'
    with open(yaml_path, 'w', encoding='utf-8') as f:
        f.write(yaml_content)
    
    print(f"✓ 创建配置文件: {yaml_path}")
    
    # 检查是否有数据
    train_dir = Path('datasets/stationery_detection/images/train')
    train_images = list(train_dir.glob('*.jpg')) + list(train_dir.glob('*.png'))
    
    if len(train_images) == 0:
        print("\n⚠ 未检测到训练数据")
        print("\n请选择以下方案之一:")
        print("\n方案1: 使用Roboflow下载现成数据集 (推荐)")
        print("  1. 访问 https://universe.roboflow.com/")
        print("  2. 搜索 'stationery' 或 'school supplies'")
        print("  3. 下载YOLOv8格式数据集")
        print("  4. 解压到 datasets/stationery_detection/")
        
        print("\n方案2: 使用COCO预训练模型直接测试")
        print("  - 跳过训练,直接使用YOLOv8预训练模型")
        print("  - 可以检测book和phone")
        print("  - 后续可以用自己的数据微调")
        
        print("\n方案3: 自己拍摄并标注")
        print("  - 拍摄50-100张图片")
        print("  - 使用Roboflow标注")
        print("  - 导出YOLOv8格式")
        
        return False
    
    print(f"\n✓ 检测到 {len(train_images)} 张训练图片")
    return True

def download_pretrained_model():
    """下载YOLOv8预训练模型"""
    print("\n" + "="*60)
    print("下载预训练模型")
    print("="*60)
    
    try:
        from ultralytics import YOLO
        
        print("\n正在下载YOLOv8n预训练模型...")
        model = YOLO('yolov8n.pt')
        print("✓ 预训练模型下载完成")
        
        return True
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        return False

def test_pretrained_model():
    """测试预训练模型"""
    print("\n" + "="*60)
    print("测试预训练模型")
    print("="*60)
    
    try:
        from ultralytics import YOLO
        import cv2
        import numpy as np
        
        # 加载预训练模型
        model = YOLO('yolov8n.pt')
        
        print("\n预训练模型可以检测的类别:")
        print(model.names)
        
        print("\n相关类别:")
        relevant_classes = ['book', 'cell phone', 'laptop', 'keyboard', 'mouse']
        for idx, name in model.names.items():
            if any(cls in name.lower() for cls in ['book', 'phone', 'laptop', 'keyboard', 'mouse']):
                print(f"  {idx}: {name}")
        
        print("\n✓ 预训练模型可以直接用于检测部分物品")
        print("  - book (书本)")
        print("  - cell phone (手机)")
        
        return True
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False

def create_sample_training_script():
    """创建示例训练脚本"""
    script_content = """# 快速训练示例
from ultralytics import YOLO

# 加载预训练模型
model = YOLO('yolov8n.pt')

# 训练 (需要准备好数据集)
results = model.train(
    data='datasets/stationery_detection/data.yaml',
    epochs=50,  # 快速测试用50轮
    imgsz=640,
    batch=8,
    device='cuda' if torch.cuda.is_available() else 'cpu',
    project='runs/train',
    name='stationery_quick',
)

# 验证
metrics = model.val()
print(f"mAP50: {metrics.box.map50:.3f}")

# 导出
model.export(format='onnx')
"""
    
    with open('quick_train_example.py', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("\n✓ 创建示例脚本: quick_train_example.py")

def main():
    print("="*60)
    print("YOLO文具检测 - 快速开始")
    print("="*60)
    
    # 检查ultralytics
    try:
        from ultralytics import YOLO
        print("\n✓ ultralytics已安装")
    except ImportError:
        print("\n✗ ultralytics未安装")
        print("\n请运行以下命令安装:")
        print("  pip install ultralytics")
        print("\n或运行:")
        print("  install_yolo_dependencies.bat")
        return
    
    # 检查PyTorch
    try:
        import torch
        print(f"✓ PyTorch已安装 (版本: {torch.__version__})")
        print(f"  CUDA可用: {torch.cuda.is_available()}")
    except ImportError:
        print("✗ PyTorch未安装")
        print("请先安装PyTorch: https://pytorch.org/")
        return
    
    # 准备数据集结构
    has_data = setup_minimal_dataset()
    
    # 下载预训练模型
    download_pretrained_model()
    
    # 测试预训练模型
    test_pretrained_model()
    
    # 创建示例脚本
    create_sample_training_script()
    
    print("\n" + "="*60)
    print("下一步操作")
    print("="*60)
    
    if has_data:
        print("\n✓ 数据集已准备好,可以开始训练:")
        print("  python scripts/train_yolo_model.py")
    else:
        print("\n选项1: 下载Roboflow数据集")
        print("  1. 访问 https://universe.roboflow.com/")
        print("  2. 搜索 'stationery detection'")
        print("  3. 下载YOLOv8格式")
        print("  4. 解压到 datasets/stationery_detection/")
        print("  5. 运行 python scripts/train_yolo_model.py")
        
        print("\n选项2: 使用预训练模型测试")
        print("  python test_yolo_simple.py")
        
        print("\n选项3: 准备自己的数据")
        print("  1. 拍摄50-100张图片")
        print("  2. 使用Roboflow标注 (https://roboflow.com/)")
        print("  3. 导出YOLOv8格式")
        print("  4. 放入 datasets/stationery_detection/")
    
    print("\n" + "="*60)
    print("推荐的Roboflow数据集:")
    print("="*60)
    print("\n搜索关键词:")
    print("  - 'stationery detection'")
    print("  - 'school supplies'")
    print("  - 'desk objects'")
    print("  - 'office supplies'")
    
    print("\n选择标准:")
    print("  ✓ 包含pen, pencil, book等类别")
    print("  ✓ 至少500张图片")
    print("  ✓ 已标注好的数据集")
    print("  ✓ YOLOv8格式")

if __name__ == '__main__':
    main()
