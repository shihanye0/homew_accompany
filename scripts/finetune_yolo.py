"""
YOLO模型微调脚本
基于最佳检查点继续训练，启用余弦退火+降低学习率优化泛化能力
"""
import os
import sys
from pathlib import Path
from datetime import datetime

def finetune_model():
    """从best.pt继续训练，启用优化"""
    from ultralytics import YOLO
    import torch

    print("="*60)
    print("YOLO模型微调优化")
    print("="*60)

    # 加载最佳模型
    best_model_path = Path('runs/train/yolo_stationery_5class/weights/best.pt')
    if not best_model_path.exists():
        print(f"✗ 未找到最佳模型: {best_model_path}")
        return None

    print(f"\n✓ 加载最佳模型: {best_model_path}")

    # 创建模型
    model = YOLO(str(best_model_path))

    # 获取当前epoch数
    results_csv = Path('runs/train/yolo_stationery_5class/results.csv')
    if results_csv.exists():
        with open(results_csv, 'r') as f:
            lines = f.readlines()
            current_epochs = len(lines) - 1  # 减去表头
        print(f"✓ 当前训练到 Epoch {current_epochs}")

    print("\n" + "="*60)
    print("微调配置")
    print("="*60)
    print("优化策略: 余弦退火 + 降低学习率")
    print("-" * 40)
    print("  • 初始学习率: 0.01 → 0.001 (降低10倍)")
    print("  • 最终学习率: 0.01 → 0.0001")
    print("  • 余弦退火: false → true")
    print("  • 早停耐心: 20 → 10 (加快止损)")
    print("  • 继续训练: 剩余 epochs")
    print("="*60)

    # 剩余训练轮数
    remaining_epochs = max(50, 100 - current_epochs)
    print(f"\n继续训练 {remaining_epochs} epochs...")

    try:
        # 从best.pt加载，使用新的超参数继续训练
        results = model.train(
            # 数据配置
            data='datasets/new_stationery_5class/data.yaml',
            epochs=remaining_epochs,
            imgsz=640,
            batch=16,
            device='cuda' if torch.cuda.is_available() else 'cpu',
            workers=4,

            # 加载已有权重继续训练（非resume，保留自定义参数能力）
            # 模型已从best.pt加载，这里指定继续训练

            # 优化器配置 - 核心优化
            optimizer='AdamW',
            lr0=0.001,          # 降低10倍，从头开始新的学习率调度
            lrf=0.0001,         # 更低的最终学习率
            momentum=0.937,
            weight_decay=0.0005,

            # 余弦退火 - 关键优化
            cos_lr=True,        # 启用余弦退火

            # 早停策略
            patience=10,        # 加快止损

            # 保存配置 - 新项目避免覆盖
            save=True,
            project='runs/train',
            name=f'yolo_stationery_5class_ft_{datetime.now().strftime("%H%M%S")}',
            exist_ok=True,

            # 其他配置
            verbose=True,
            plots=True,
            amp=True,
            close_mosaic=10,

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
            mixup=0.15,
        )

        print("\n✓ 微调完成!")
        return results

    except KeyboardInterrupt:
        print("\n\n训练被中断")
        return None
    except Exception as e:
        print(f"\n✗ 微调失败: {e}")
        return None


if __name__ == '__main__':
    finetune_model()
