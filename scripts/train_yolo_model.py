"""
YOLO文具检测模型训练脚本
使用YOLOv8训练自定义文具检测模型
"""
import os
import sys
from pathlib import Path
import torch
from datetime import datetime

def check_environment():
    """检查训练环境"""
    print("="*60)
    print("环境检查")
    print("="*60)
    
    # 检查PyTorch
    print(f"\nPyTorch版本: {torch.__version__}")
    
    # 检查CUDA
    cuda_available = torch.cuda.is_available()
    print(f"CUDA可用: {cuda_available}")
    
    if cuda_available:
        print(f"CUDA版本: {torch.version.cuda}")
        print(f"GPU设备: {torch.cuda.get_device_name(0)}")
        device = 'cuda'
    else:
        print("⚠ 未检测到GPU,将使用CPU训练(速度较慢)")
        device = 'cpu'
    
    # 检查ultralytics
    try:
        from ultralytics import YOLO
        print("✓ ultralytics已安装")
    except ImportError:
        print("✗ ultralytics未安装")
        print("请运行: pip install ultralytics")
        sys.exit(1)
    
    return device

def check_dataset():
    """检查数据集"""
    print("\n" + "="*60)
    print("数据集检查")
    print("="*60)
    
    data_yaml = Path('datasets/stationery_detection/data.yaml')
    
    if not data_yaml.exists():
        print("✗ 未找到data.yaml配置文件")
        print("请先运行: python scripts/download_dataset.py")
        return False
    
    train_dir = Path('datasets/stationery_detection/images/train')
    val_dir = Path('datasets/stationery_detection/images/val')
    
    if not train_dir.exists() or not val_dir.exists():
        print("✗ 未找到训练/验证数据目录")
        return False
    
    train_images = list(train_dir.glob('*.jpg')) + list(train_dir.glob('*.png'))
    val_images = list(val_dir.glob('*.jpg')) + list(val_dir.glob('*.png'))
    
    print(f"\n训练集图片: {len(train_images)}")
    print(f"验证集图片: {len(val_images)}")
    
    if len(train_images) == 0:
        print("\n✗ 训练集为空!")
        print("请先下载数据集: python scripts/download_dataset.py")
        return False
    
    # 检查标注文件
    train_labels = Path('datasets/stationery_detection/labels/train')
    label_count = len(list(train_labels.glob('*.txt'))) if train_labels.exists() else 0
    
    print(f"标注文件: {label_count}")
    
    if label_count == 0:
        print("\n⚠ 警告: 未找到标注文件!")
        print("请确保labels目录包含对应的.txt标注文件")
        return False
    
    print("\n✓ 数据集检查通过")
    return True

def train_model(device='cuda', epochs=100, batch_size=16, img_size=640):
    """训练YOLO模型"""
    from ultralytics import YOLO
    
    print("\n" + "="*60)
    print("开始训练")
    print("="*60)
    
    # 创建模型
    print("\n加载预训练模型...")
    model = YOLO('yolov8n.pt')  # nano版本,速度快
    
    # 训练参数
    print(f"\n训练配置:")
    print(f"  设备: {device}")
    print(f"  轮数: {epochs}")
    print(f"  批次大小: {batch_size}")
    print(f"  图像大小: {img_size}")
    
    # 开始训练
    print("\n开始训练... (这可能需要几个小时)")
    print("提示: 可以使用Ctrl+C中断训练")
    
    try:
        results = model.train(
            data='datasets/stationery_detection/data.yaml',
            epochs=epochs,
            imgsz=img_size,
            batch=batch_size,
            device=device,
            workers=4,
            patience=20,
            save=True,
            project='runs/train',
            name=f'stationery_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            
            # 数据增强
            hsv_h=0.015,
            hsv_s=0.7,
            hsv_v=0.4,
            degrees=10.0,
            translate=0.1,
            scale=0.5,
            flipud=0.5,
            fliplr=0.5,
            mosaic=1.0,
            
            # 优化器
            optimizer='AdamW',
            lr0=0.01,
            lrf=0.01,
            momentum=0.937,
            weight_decay=0.0005,
            
            # 其他
            verbose=True,
            plots=True,
        )
        
        print("\n✓ 训练完成!")
        return results
        
    except KeyboardInterrupt:
        print("\n\n训练被中断")
        print("已保存的检查点可以在 runs/train/ 目录找到")
        return None
    except Exception as e:
        print(f"\n✗ 训练失败: {e}")
        return None

def evaluate_model(model_path):
    """评估模型"""
    from ultralytics import YOLO
    
    print("\n" + "="*60)
    print("模型评估")
    print("="*60)
    
    if not Path(model_path).exists():
        print(f"✗ 模型文件不存在: {model_path}")
        return
    
    model = YOLO(model_path)
    
    # 在验证集上评估
    print("\n正在评估模型...")
    results = model.val(data='datasets/stationery_detection/data.yaml')
    
    # 打印结果
    print("\n" + "="*60)
    print("评估结果")
    print("="*60)
    print(f"\nmAP50: {results.box.map50:.3f}")
    print(f"mAP50-95: {results.box.map:.3f}")
    
    # 每个类别的性能
    print("\n各类别性能:")
    print("-" * 40)
    for i, name in enumerate(results.names.values()):
        print(f"{name:12s}: mAP50={results.box.maps[i]:.3f}")
    
    return results

def export_model(model_path, output_path='models/yolo_stationery.pt'):
    """导出模型到指定位置"""
    import shutil
    
    print("\n" + "="*60)
    print("导出模型")
    print("="*60)
    
    if not Path(model_path).exists():
        print(f"✗ 模型文件不存在: {model_path}")
        return False
    
    # 创建models目录
    Path('models').mkdir(exist_ok=True)
    
    # 复制模型
    shutil.copy(model_path, output_path)
    print(f"\n✓ 模型已导出到: {output_path}")
    
    # 更新README
    readme_path = Path('models/README.md')
    with open(readme_path, 'a', encoding='utf-8') as f:
        f.write(f"\n\n## 训练完成\n")
        f.write(f"- 训练时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"- 模型文件: {output_path}\n")
        f.write(f"- 原始训练结果: {model_path}\n")
    
    print(f"✓ 更新README: {readme_path}")
    
    return True

def main():
    print("="*60)
    print("YOLO文具检测模型训练")
    print("="*60)
    
    # 检查环境
    device = check_environment()
    
    # 检查数据集
    if not check_dataset():
        print("\n请先准备数据集后再训练")
        sys.exit(1)
    
    # 训练参数
    print("\n" + "="*60)
    print("训练参数配置")
    print("="*60)
    
    print("\n推荐配置:")
    print("1. 快速测试: epochs=50, batch=8")
    print("2. 标准训练: epochs=100, batch=16 (推荐)")
    print("3. 高质量: epochs=150, batch=16")
    
    use_default = input("\n使用默认配置? (y/n): ").strip().lower()
    
    if use_default == 'y':
        epochs = 100
        batch_size = 16 if device == 'cuda' else 8
        img_size = 640
    else:
        epochs = int(input("训练轮数 (默认100): ") or "100")
        batch_size = int(input(f"批次大小 (默认{'16' if device == 'cuda' else '8'}): ") or ("16" if device == 'cuda' else "8"))
        img_size = int(input("图像大小 (默认640): ") or "640")
    
    # 开始训练
    results = train_model(device, epochs, batch_size, img_size)
    
    if results is None:
        print("\n训练未完成")
        return
    
    # 找到最佳模型
    # YOLOv8会自动保存best.pt和last.pt
    train_dir = Path('runs/train')
    latest_run = max(train_dir.glob('stationery_*'), key=os.path.getmtime)
    best_model = latest_run / 'weights' / 'best.pt'
    
    print(f"\n最佳模型: {best_model}")
    
    # 评估模型
    evaluate_model(str(best_model))
    
    # 导出模型
    export_choice = input("\n是否导出模型到models/yolo_stationery.pt? (y/n): ").strip().lower()
    if export_choice == 'y':
        export_model(str(best_model))
    
    print("\n" + "="*60)
    print("训练完成!")
    print("="*60)
    print(f"\n训练结果保存在: {latest_run}")
    print(f"最佳模型: {best_model}")
    print("\n下一步:")
    print("1. 查看训练曲线: runs/train/stationery_*/")
    print("2. 测试模型: python scripts/test_yolo_model.py")
    print("3. 集成到系统: 将模型复制到models/yolo_stationery.pt")

if __name__ == '__main__':
    main()
