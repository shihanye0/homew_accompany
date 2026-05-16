"""
下载开源数据集用于YOLO文具检测训练
使用Roboflow API下载预标注的文具数据集
"""
import os
import sys
from pathlib import Path
import urllib.request
import zipfile
import shutil

def create_directories():
    """创建必要的目录结构"""
    dirs = [
        'datasets/stationery_detection/images/train',
        'datasets/stationery_detection/images/val',
        'datasets/stationery_detection/labels/train',
        'datasets/stationery_detection/labels/val',
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✓ 创建目录: {dir_path}")

def download_roboflow_dataset():
    """
    从Roboflow下载文具检测数据集
    这里使用一个公开的文具检测数据集
    """
    print("\n" + "="*60)
    print("方案1: 使用Roboflow公开数据集")
    print("="*60)
    print("\n由于Roboflow需要API key,我们提供两种方案:")
    print("\n方案A: 手动下载 (推荐)")
    print("1. 访问: https://universe.roboflow.com/")
    print("2. 搜索: 'stationery detection' 或 'school supplies'")
    print("3. 选择一个数据集,点击 'Download Dataset'")
    print("4. 选择格式: YOLOv8")
    print("5. 下载并解压到: datasets/stationery_detection/")
    
    print("\n方案B: 使用Roboflow API")
    print("如果你有Roboflow账号,可以获取API key:")
    
    api_key = input("\n请输入Roboflow API key (直接回车跳过): ").strip()
    
    if api_key:
        try:
            from roboflow import Roboflow
            rf = Roboflow(api_key=api_key)
            
            # 这里使用一个示例项目,你需要替换为实际的项目
            print("\n正在下载数据集...")
            project = rf.workspace("your-workspace").project("stationery-detection")
            dataset = project.version(1).download("yolov8", location="datasets/stationery_detection")
            
            print("✓ 数据集下载完成!")
            return True
        except Exception as e:
            print(f"✗ 下载失败: {e}")
            print("请使用方案A手动下载")
            return False
    else:
        print("\n跳过自动下载,请手动下载数据集")
        return False

def download_coco_subset():
    """
    下载COCO数据集的相关类别子集
    """
    print("\n" + "="*60)
    print("方案2: 下载COCO数据集子集")
    print("="*60)
    print("\nCOCO数据集包含 book 和 cell phone 类别")
    print("完整数据集较大(~20GB),建议使用Roboflow方案")
    
    choice = input("\n是否下载COCO子集? (y/n): ").strip().lower()
    
    if choice == 'y':
        print("\n由于COCO数据集较大,建议使用以下命令手动下载:")
        print("\n# 安装fiftyone")
        print("pip install fiftyone")
        print("\n# 下载特定类别")
        print("python -c \"")
        print("import fiftyone as fo")
        print("import fiftyone.zoo as foz")
        print("dataset = foz.load_zoo_dataset(")
        print("    'coco-2017',")
        print("    split='train',")
        print("    label_types=['detections'],")
        print("    classes=['book', 'cell phone'],")
        print("    max_samples=1000")
        print(")\"")
        
        return False
    
    return False

def create_data_yaml():
    """创建YOLOv8数据集配置文件"""
    yaml_content = """# YOLO文具检测数据集配置
path: ../datasets/stationery_detection  # 数据集根目录
train: images/train  # 训练图像路径
val: images/val      # 验证图像路径

# 类别数量
nc: 8

# 类别名称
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
    
    print(f"\n✓ 创建配置文件: {yaml_path}")

def check_dataset_status():
    """检查数据集状态"""
    print("\n" + "="*60)
    print("数据集状态检查")
    print("="*60)
    
    train_images = Path('datasets/stationery_detection/images/train')
    val_images = Path('datasets/stationery_detection/images/val')
    
    train_count = len(list(train_images.glob('*.jpg'))) + len(list(train_images.glob('*.png'))) if train_images.exists() else 0
    val_count = len(list(val_images.glob('*.jpg'))) + len(list(val_images.glob('*.png'))) if val_images.exists() else 0
    
    print(f"\n训练集图片数量: {train_count}")
    print(f"验证集图片数量: {val_count}")
    
    if train_count == 0:
        print("\n⚠ 警告: 未检测到训练数据!")
        print("请按照上述方案下载数据集")
        return False
    else:
        print("\n✓ 数据集准备就绪,可以开始训练!")
        return True

def main():
    print("="*60)
    print("YOLO文具检测数据集下载工具")
    print("="*60)
    
    # 创建目录结构
    create_directories()
    
    # 创建配置文件
    create_data_yaml()
    
    # 尝试下载数据集
    print("\n" + "="*60)
    print("数据集下载选项")
    print("="*60)
    print("\n推荐方案:")
    print("1. Roboflow Universe - 现成的标注数据集")
    print("2. COCO数据集子集 - 包含book和phone")
    print("3. 自己拍摄标注 - 最适合实际场景")
    
    download_roboflow_dataset()
    
    # 检查数据集状态
    check_dataset_status()
    
    print("\n" + "="*60)
    print("下一步操作")
    print("="*60)
    print("\n1. 如果已有数据集,运行训练脚本:")
    print("   python scripts/train_yolo_model.py")
    print("\n2. 如果需要补充自定义数据:")
    print("   - 拍摄50-100张图片")
    print("   - 使用Roboflow标注: https://roboflow.com/")
    print("   - 导出为YOLOv8格式")
    print("   - 合并到datasets/stationery_detection/")

if __name__ == '__main__':
    main()
