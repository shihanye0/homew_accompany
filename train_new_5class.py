"""
训练新的YOLO检测模型
支持4类别(pen/phone/ruler/eraser)和5类别(pen/phone/ruler/eraser/water_bottle)

数据来源:
- pen/phone/ruler/eraser: 从旧数据集标注中提取 (已标注)
- water_bottle: Boss自拍照片 + LabelImg标注

使用说明:
1. 直接运行: python train_new_5class.py
2. 脚本会自动检测可用的数据
3. 推荐使用GPU进行训练
"""
import sys
import random
from pathlib import Path
import shutil
import torch
from datetime import datetime

# 项目根目录
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# ========== 可选类别配置 ==========
ALL_CLASSES = ['pen', 'phone', 'ruler', 'eraser', 'water_bottle']
OLD_CLASS_MAP = {  # 旧数据集的类别索引 -> 新类别名
    0: 'pen', 1: 'pencil', 2: 'eraser', 3: 'ruler',
    4: 'book', 5: 'notebook', 6: 'phone', 7: 'toy'
}

# 数据目录
CRAWLED_DIR = PROJECT_ROOT / "datasets" / "new_stationery_5class" / "crawled"
OLD_DATASET_DIR = PROJECT_ROOT / "datasets" / "stationery_detection"
OUTPUT_DATA_DIR = PROJECT_ROOT / "datasets" / "train_5class"
MODEL_OUTPUT_DIR = PROJECT_ROOT / "models"


def check_environment():
    """检查训练环境"""
    print("=" * 60)
    print("环境检查")
    print("=" * 60)

    print(f"\nPyTorch版本: {torch.__version__}")

    cuda_available = torch.cuda.is_available()
    print(f"CUDA可用: {cuda_available}")

    if cuda_available:
        print(f"CUDA版本: {torch.version.cuda}")
        print(f"GPU设备: {torch.cuda.get_device_name(0)}")
        device = 'cuda'
    else:
        print("⚠ 未检测到GPU,将使用CPU训练(速度较慢)")
        device = 'cpu'

    try:
        from ultralytics import YOLO
        print("✓ ultralytics已安装")
    except ImportError:
        print("✗ ultralytics未安装")
        print("请运行: pip install ultralytics")
        sys.exit(1)

    return device


def scan_data_status():
    """扫描所有可用数据"""
    print("\n" + "=" * 60)
    print("数据状态扫描")
    print("=" * 60)

    class_data = {cls: {'train': 0, 'val': 0, 'total': 0} for cls in ALL_CLASSES}

    # 从旧数据集统计 pen/phone/ruler/eraser
    if OLD_DATASET_DIR.exists():
        for split in ['train', 'val']:
            lbl_dir = OLD_DATASET_DIR / "labels" / split
            if lbl_dir.exists():
                for lbl_file in lbl_dir.glob("*.txt"):
                    if lbl_file.stat().st_size == 0:
                        continue
                    with open(lbl_file, 'r', encoding='utf-8') as f:
                        for line in f:
                            parts = line.strip().split()
                            if not parts:
                                continue
                            old_id = int(parts[0])
                            new_cls = OLD_CLASS_MAP.get(old_id)
                            if new_cls in class_data:
                                class_data[new_cls][split] += 1

    # 从爬取目录统计 eraser/water_bottle/ruler
    if CRAWLED_DIR.exists():
        for cls_name in ['eraser', 'water_bottle', 'ruler']:
            class_dir = CRAWLED_DIR / cls_name
            if class_dir.exists():
                for img_path in class_dir.glob("*.jpg"):
                    lbl_path = class_dir / f"{img_path.stem}.txt"
                    if lbl_path.exists() and lbl_path.stat().st_size > 0:
                        if cls_name in class_data:
                            class_data[cls_name]['train' if random.random() < 0.8 else 'val'] += 1

    # 打印状态
    print(f"\n{'类别':<15} {'Train':>8} {'Val':>8} {'Total':>8} {'状态':<10}")
    print("-" * 55)
    usable_classes = []
    for cls in ALL_CLASSES:
        d = class_data[cls]
        d['total'] = d['train'] + d['val']
        status = "✅ 充足" if d['total'] >= 100 else "⚠️ 不足" if d['total'] >= 30 else "❌ 无数据"
        if d['total'] >= 30:
            usable_classes.append(cls)
        print(f"{cls:<15} {d['train']:>8} {d['val']:>8} {d['total']:>8} {status:<10}")

    print(f"\n可训练的类别: {usable_classes}")
    return class_data, usable_classes


def prepare_dataset(target_classes):
    """准备训练数据集"""
    print("\n" + "=" * 60)
    print(f"准备数据集 (目标类别: {target_classes})")
    print("=" * 60)

    # 创建输出目录
    train_img = OUTPUT_DATA_DIR / "images" / "train"
    val_img = OUTPUT_DATA_DIR / "images" / "val"
    train_lbl = OUTPUT_DATA_DIR / "labels" / "train"
    val_lbl = OUTPUT_DATA_DIR / "labels" / "val"

    for d in [train_img, val_img, train_lbl, val_lbl]:
        d.mkdir(parents=True, exist_ok=True)

    # 目标类别索引
    target_idx = {cls: i for i, cls in enumerate(target_classes)}

    stats = {'train': 0, 'val': 0, 'skipped': 0}

    # 从旧数据集提取
    for split in ['train', 'val']:
        old_img_dir = OLD_DATASET_DIR / "images" / split
        old_lbl_dir = OLD_DATASET_DIR / "labels" / split
        if not old_img_dir.exists():
            continue

        for img_file in old_img_dir.glob("*.jpg"):
            lbl_file = old_lbl_dir / f"{img_file.stem}.txt"
            if not lbl_file.exists() or lbl_file.stat().st_size == 0:
                continue

            valid_lines = []
            with open(lbl_file, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split()
                    if not parts:
                        continue
                    old_id = int(parts[0])
                    old_cls = OLD_CLASS_MAP.get(old_id)
                    if old_cls not in target_classes:
                        continue
                    new_id = target_idx[old_cls]
                    valid_lines.append(f"{new_id} {' '.join(parts[1:])}\n")

            if valid_lines:
                out_img = (train_img if split == 'train' else val_img) / img_file.name
                out_lbl = (train_lbl if split == 'train' else val_lbl) / f"{img_file.stem}.txt"
                shutil.copy2(img_file, out_img)
                with open(out_lbl, 'w', encoding='utf-8') as f:
                    f.writelines(valid_lines)
                stats[split] += 1

    # 从爬取目录提取 eraser/water_bottle/ruler
    for cls_name in target_classes:
        if cls_name not in ['eraser', 'water_bottle', 'ruler']:
            continue
        class_dir = CRAWLED_DIR / cls_name
        if not class_dir.exists():
            continue

        for img_path in class_dir.glob("*.jpg"):
            lbl_path = class_dir / f"{img_path.stem}.txt"
            if not lbl_path.exists() or lbl_path.stat().st_size == 0:
                continue

            # 读取标注并转换类别ID
            valid_lines = []
            with open(lbl_path, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split()
                    if not parts:
                        continue
                    new_id = target_idx[cls_name]
                    valid_lines.append(f"{new_id} {' '.join(parts[1:])}\n")

            if valid_lines:
                is_train = random.random() < 0.8
                out_img = train_img / f"{cls_name}_{img_path.name}" if is_train else val_img / f"{cls_name}_{img_path.name}"
                out_lbl = train_lbl / f"{cls_name}_{img_path.stem}.txt" if is_train else val_lbl / f"{cls_name}_{img_path.stem}.txt"
                shutil.copy2(img_path, out_img)
                with open(out_lbl, 'w', encoding='utf-8') as f:
                    f.writelines(valid_lines)
                stats['train' if is_train else 'val'] += 1

    train_count = len(list(train_img.glob("*")))
    val_count = len(list(val_img.glob("*")))
    print(f"\n数据集准备完成:")
    print(f"  train: {train_count} 张图片")
    print(f"  val: {val_count} 张图片")
    print(f"  (从旧数据: {stats['train']+stats['val']} 张)")

    # 创建 data.yaml
    yaml_path = OUTPUT_DATA_DIR / "data.yaml"
    yaml_content = f"""
# YOLO {len(target_classes)}类别模型训练配置
# 类别: {target_classes}

path: {OUTPUT_DATA_DIR.absolute()}
train: images/train
val: images/val

nc: {len(target_classes)}
names: {target_classes}
"""
    with open(yaml_path, 'w', encoding='utf-8') as f:
        f.write(yaml_content.strip())
    print(f"\n配置文件: {yaml_path}")

    return yaml_path, train_count, val_count


def train_model(yaml_path, target_classes, device='cuda', epochs=100, batch_size=16, img_size=640):
    """训练YOLO模型"""
    from ultralytics import YOLO

    print("\n" + "=" * 60)
    print("开始训练")
    print("=" * 60)

    num_classes = len(target_classes)
    model_name = f"yolo_stationery_{num_classes}class"

    print(f"\n训练配置:")
    print(f"  模型: {model_name}")
    print(f"  类别数: {num_classes}")
    print(f"  类别: {target_classes}")
    print(f"  数据: {yaml_path}")
    print(f"  设备: {device}")
    print(f"  轮数: {epochs}")
    print(f"  批次: {batch_size}")
    print(f"  图像: {img_size}")

    # 数据增强参数
    has_eraser = 'eraser' in target_classes
    eraser_count = class_data_global.get('eraser', {}).get('total', 0)
    eraser_aug = 0.15 if (has_eraser and eraser_count < 100) else 0.1

    print(f"\n加载预训练模型 yolov8n.pt...")
    model = YOLO('yolov8n.pt')

    print("\n开始训练...")
    results = model.train(
        data=str(yaml_path),
        epochs=epochs,
        imgsz=img_size,
        batch=batch_size,
        device=device,
        workers=4,
        patience=20,
        save=True,
        project=str(PROJECT_ROOT / 'runs' / 'train'),
        name=f'{model_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}',

        # 数据增强
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=15.0,
        translate=0.1,
        scale=0.5,
        flipud=0.3,
        fliplr=0.5,
        mosaic=1.0,
        mixup=eraser_aug,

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
    return results, model_name


def export_model(best_model_path, model_name):
    """导出模型"""
    import shutil

    print("\n" + "=" * 60)
    print("导出模型")
    print("=" * 60)

    MODEL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = MODEL_OUTPUT_DIR / f"{model_name}.pt"
    shutil.copy2(best_model_path, output_path)
    print(f"\n✓ 模型已导出到: {output_path}")

    # 导出到client目录
    client_dir = PROJECT_ROOT / "client" / "models"
    client_dir.mkdir(parents=True, exist_ok=True)
    client_path = client_dir / f"{model_name}.pt"
    shutil.copy2(best_model_path, client_path)
    print(f"✓ 客户端模型: {client_path}")

    return output_path


# 全局变量用于数据统计
class_data_global = {}


def main():
    print("=" * 60)
    print("YOLO 检测模型训练")
    print("=" * 60)

    # 1. 检查环境
    device = check_environment()

    # 2. 扫描数据
    class_data, usable_classes = scan_data_status()
    global class_data_global
    class_data_global = class_data

    if len(usable_classes) < 2:
        print(f"\n❌ 可用类别不足: {usable_classes}")
        print("请先准备更多数据")
        return

    # 3. 选择训练类别
    print("\n" + "=" * 60)
    print("选择训练类别")
    print("=" * 60)
    print(f"\n可用类别: {usable_classes}")
    print(f"\n选项:")
    print(f"  1. 训练所有可用类别 (自动检测)")
    print(f"  2. 仅训练 4 类别 (pen/phone/ruler/eraser) - 需要 eraser>=30")
    print(f"  3. 仅训练 3 类别 (pen/phone/ruler) - 数据最充足")
    print(f"  4. 手动选择类别")

    choice = input("\n选择 (默认1): ").strip()

    if choice == '2':
        target = [c for c in ['pen', 'phone', 'ruler', 'eraser'] if c in usable_classes]
        if len(target) < 3:
            print(f"⚠ eraser 数据不足，将仅训练 {target}")
    elif choice == '3':
        target = [c for c in ['pen', 'phone', 'ruler'] if c in usable_classes]
    elif choice == '4':
        print(f"\n可用的类别: {usable_classes}")
        selected = input("输入要训练的类别(逗号分隔): ").strip()
        target = [c.strip() for c in selected.split(',') if c.strip() in usable_classes]
    else:
        target = usable_classes

    if len(target) < 2:
        print("❌ 至少需要2个类别才能训练")
        return

    print(f"\n选定的训练类别: {target}")

    # 4. 准备数据集
    yaml_path, train_count, _ = prepare_dataset(target)

    if train_count == 0:
        print("❌ 训练集为空")
        return

    # 5. 训练参数
    print("\n" + "=" * 60)
    print("训练参数")
    print("=" * 60)
    print("\n推荐配置:")
    print("  1. 快速测试: epochs=50, batch=8")
    print("  2. 标准训练: epochs=100, batch=16 (推荐)")
    print("  3. 高质量: epochs=150, batch=16")

    choice2 = input("\n选择 (默认2): ").strip()
    if choice2 == '1':
        epochs, batch_size, img_size = 50, 8, 640
    elif choice2 == '3':
        epochs, batch_size, img_size = 150, 16, 640
    else:
        epochs, batch_size, img_size = 100, 16, 640

    # 6. 训练
    _, model_name = train_model(yaml_path, target, device, epochs, batch_size, img_size)

    # 7. 找最佳模型并导出
    train_dir = PROJECT_ROOT / 'runs' / 'train'
    if train_dir.exists():
        runs = sorted(train_dir.glob(f'{model_name}_*'), key=lambda p: p.stat().st_mtime, reverse=True)
        if runs:
            best = runs[0] / 'weights' / 'best.pt'
            if best.exists():
                export_model(str(best), model_name)

                # 评估
                print("\n" + "=" * 60)
                print("评估结果")
                print("=" * 60)
                from ultralytics import YOLO
                model = YOLO(str(best))
                eval_res = model.val(data=str(yaml_path))
                print(f"\nmAP50: {eval_res.box.map50:.3f}")
                print(f"mAP50-95: {eval_res.box.map:.3f}")

    print("\n" + "=" * 60)
    print("训练完成!")
    print("=" * 60)

    num_classes = len(target)
    if 'water_bottle' not in target:
        print(f"\n📌 提示: 当前是 {num_classes} 类别模型")
        print("  等你自拍水杯照片后，运行同一脚本训练5类别模型")
        print("  训练命令: 将water_bottle照片放入 datasets/new_stationery_5class/crawled/water_bottle/")
        print("  然后用LabelImg标注，最后再次运行 python train_new_5class.py")


if __name__ == '__main__':
    main()
