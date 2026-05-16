"""
YOLO训练脚本 - 使用已增强的数据集
训练5类别文具检测模型
"""
import shutil
from pathlib import Path

from ultralytics import YOLO
import torch

PROJECT_ROOT = Path(__file__).parent
MODEL_NAME = "yolo_stationery_5class"


def export_model(best_pt: Path):
    output_path = PROJECT_ROOT / "models" / f"{MODEL_NAME}.pt"
    output_path.parent.mkdir(exist_ok=True)
    shutil.copy2(str(best_pt), str(output_path))
    print(f"\n模型已导出: {output_path}")

    client_path = PROJECT_ROOT / "client" / "models" / f"{MODEL_NAME}.pt"
    client_path.parent.mkdir(exist_ok=True)
    shutil.copy2(str(best_pt), str(client_path))
    print(f"客户端模型: {client_path}")


if __name__ == '__main__':
    print("=" * 60)
    print("YOLO 5类别训练")
    print("=" * 60)

    print(f"\nPyTorch版本: {torch.__version__}")
    print(f"CUDA可用: {torch.cuda.is_available()}")
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("使用CPU训练")

    DATA_YAML = PROJECT_ROOT / "datasets" / "new_stationery_5class" / "data.yaml"
    print(f"\n数据配置: {DATA_YAML}")
    print(f"设备: {device}")

    print("\n加载 yolov8n.pt 预训练权重...")
    model = YOLO('yolov8n.pt')

    print("\n开始训练...")
    print("=" * 60)

    results = model.train(
        data=str(DATA_YAML),
        epochs=100,
        imgsz=416,
        batch=8,
        device=device,
        workers=2,
        patience=20,
        save=True,
        project=str(PROJECT_ROOT / 'runs' / 'train'),
        name=MODEL_NAME,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=15.0,
        translate=0.1,
        scale=0.5,
        flipud=0.3,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.15,
        optimizer='AdamW',
        lr0=0.01,
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        verbose=True,
        plots=True,
    )

    print("\n" + "=" * 60)
    print("训练完成!")
    print("=" * 60)

    best_pt = PROJECT_ROOT / 'runs' / 'train' / MODEL_NAME / 'weights' / 'best.pt'
    if best_pt.exists():
        export_model(best_pt)
    else:
        print("未找到最佳模型")