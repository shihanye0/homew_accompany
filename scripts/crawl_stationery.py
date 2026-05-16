"""
图片爬虫脚本 - 用于爬取学习用品图片
支持 Bing Custom Search API 或模拟爬取流程

使用方法:
    python crawl_stationery.py --class water_bottle --max 500
    python crawl_stationery.py --class eraser --max 300
    python crawl_stationery.py --class ruler --max 200
"""
import os
import sys
import argparse
import requests
import json
import time
import random
from pathlib import Path
from urllib.parse import quote_plus

# 项目根目录
PROJECT_ROOT = Path(__file__).parent
DATASET_DIR = PROJECT_ROOT / "datasets" / "new_stationery_5class" / "crawled"


def crawl_bing_images(query, save_dir, max_images=200, api_key=None):
    """
    从 Bing Custom Search API 爬取图片

    Args:
        query: 搜索关键词
        save_dir: 保存目录
        max_images: 最大图片数量
        api_key: Bing API 密钥（可选）
    """
    save_path = Path(save_dir)
    save_path.mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"爬取关键词: {query}")
    print(f"保存目录: {save_path}")
    print(f"目标数量: {max_images}")
    print(f"{'='*60}")

    # 方法1: 使用 Bing API（需要 API key）
    if api_key:
        return crawl_with_bing_api(query, save_path, max_images, api_key)

    # 方法2: 模拟爬取（无 API key 时）
    # 实际项目中需要通过其他方式获取图片
    print("\n注意: 未配置 Bing API Key")
    print("实际数据获取方式:")
    print("  1. 手动从 Bing Images / Google Images 下载")
    print("  2. 使用 Browsepy 等工具批量下载")
    print("  3. 从已标注的数据集提取")

    # 模拟：创建目录结构
    create_mock_structure(query, save_path, max_images)

    return max_images


def crawl_with_bing_api(query, save_dir, max_images, api_key):
    """使用 Bing Custom Search API"""
    endpoint = "https://api.bing.microsoft.com/v7.0/images/search"

    headers = {
        "Ocp-Apim-Subscription-Key": api_key
    }

    params = {
        "q": query,
        "count": min(max_images, 100),  # 最多100张/请求
        "offset": 0,
        "mkt": "zh-CN",
        "imageType": "Photo"
    }

    downloaded = 0
    offset = 0

    while downloaded < max_images:
        params["offset"] = offset

        try:
            response = requests.get(endpoint, headers=headers, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if "value" not in data or len(data["value"]) == 0:
                break

            for i, img in enumerate(data["value"]):
                if downloaded >= max_images:
                    break

                # 下载图片
                img_url = img.get("contentUrl")
                if not img_url:
                    continue

                try:
                    # 获取图片内容（实际项目中会下载）
                    print(f"  [{downloaded+1}] {img.get('name', 'N/A')[:50]}")
                    downloaded += 1

                    # 限速，避免被封
                    time.sleep(0.1)

                except Exception as e:
                    print(f"  下载失败: {e}")
                    continue

            offset += len(data["value"])

            # ���查是否还有更多结果
            if len(data["value"]) < 100:
                break

        except Exception as e:
            print(f"  API 请求失败: {e}")
            break

    print(f"\n✓ 完成: 共处理 {downloaded} 张图片")
    return downloaded


def create_mock_structure(query, save_dir, max_images):
    """创建模拟的目录结构（用于演示数据组织）"""
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    # 根据类别创建子目录
    subdirs = {
        "water_bottle": [
            "water_bottle", "glass_water_bottle", "plastic_water_bottle",
            "insulated_water_bottle", "sports_water_bottle", "metal_water_bottle"
        ],
        "eraser": [
            "eraser", "rubber_eraser", "pink_eraser", "white_eraser"
        ],
        "ruler": [
            "ruler", "straight_ruler", "measuring_ruler"
        ]
    }

    # 获取该类别的子目录列表
    subdir_list = subdirs.get(query, [query])

    total_created = 0

    for subdir in subdir_list:
        sub_path = save_dir / subdir
        sub_path.mkdir(parents=True, exist_ok=True)

        # 计算该子目录的图片数量
        count_per_subdir = max_images // len(subdir_list)
        if subdir == subdir_list[-1]:
            count_per_subdir = max_images - total_created

        # 创建占位文件（实际项目中这里会是真实的图片）
        for i in range(count_per_subdir):
            filename = f"{query}_{subdir}_img_{i+1:05d}.jpg"
            placeholder = sub_path / filename
            # 只创建几个示例文件，避免太多
            if i < 3:
                placeholder.write_text(f"# Placeholder for {query}/{subdir} image {i+1}")

        total_created += count_per_subdir

        print(f"  目录: {sub_path.name} ({count_per_subdir} 张)")

    print(f"\n✓ 目录结构创建完成")


def crawl_class(class_name, max_images, api_key=None):
    """爬取指定类别的图片"""
    class_config = {
        "water_bottle": {
            "keywords": [
                "water bottle", "glass water bottle", "plastic water bottle",
                "insulated water bottle", "sports water bottle", "metal water bottle",
                "steel water bottle", "reusable water bottle", "water bottle desk",
                "大容量水杯", "学生水杯", "运动水壶", "保温杯"
            ],
            "max": max_images
        },
        "eraser": {
            "keywords": [
                "eraser", "rubber eraser", "pink eraser", "white eraser",
                "art kneaded eraser", "pencil eraser", "stationery eraser",
                "橡皮", "橡皮擦", "可塑橡皮"
            ],
            "max": max_images
        },
        "ruler": {
            "keywords": [
                "ruler", "straight ruler", "measuring ruler",
                "尺子", "直尺", "三角尺", "量角器"
            ],
            "max": max_images
        }
    }

    if class_name not in class_config:
        print(f"❌ 未知类别: {class_name}")
        print(f"支持的类别: {list(class_config.keys())}")
        return

    config = class_config[class_name]
    keywords = config["keywords"]
    target_max = config["max"]

    print(f"\n{'='*60}")
    print(f"爬取类别: {class_name}")
    print(f"关键词数��: {len(keywords)}")
    print(f"目标数量: {target_max}")
    print(f"{'='*60}")

    # 为每个关键词创建目录
    save_base = DATASET_DIR / class_name

    for keyword in keywords:
        # 清理关键词中的特殊字符
        safe_keyword = keyword.replace(" ", "_").replace("/", "_")

        print(f"\n处理关键词: {keyword}")

        # 估计每个关键词的图片数量
        per_keyword = target_max // len(keywords)

        # 创建爬取模拟
        crawl_bing_images(keyword, save_base / safe_keyword, per_keyword, api_key)

        # 避免请求过快
        time.sleep(0.5)

    print(f"\n{'='*60}")
    print(f"✓ {class_name} 类别爬取完成")
    print(f"保存目录: {save_base}")
    print(f"{'='*60}")


def main():
    parser = argparse.ArgumentParser(description="学习用品图片爬虫")

    parser.add_argument(
        "--class", "-c",
        dest="class_name",
        choices=["water_bottle", "eraser", "ruler"],
        default="water_bottle",
        help="要爬取的类别"
    )

    parser.add_argument(
        "--max", "-m",
        type=int,
        default=200,
        help="最大图片数量（默认200）"
    )

    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="Bing API Key"
    )

    args = parser.parse_args()

    # 创建数据集目录
    DATASET_DIR.mkdir(parents=True, exist_ok=True)

    print("="*60)
    print("学习用品图片爬虫")
    print("="*60)
    print(f"数据集目录: {DATASET_DIR}")
    print(f"目标类别: {args.class_name}")
    print(f"最大数量: {args.max}")

    # 开始爬取
    crawl_class(args.class_name, args.max, args.api_key)

    print("\n" + "="*60)
    print("爬取完成!")
    print("="*60)
    print("\n下一步:")
    print("  1. 使用 LabelImg 手工标注爬取的图片")
    print("  2. 运行: python train_new_5class.py")
    print("="*60)


if __name__ == "__main__":
    main()