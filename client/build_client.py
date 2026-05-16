#!/usr/bin/env python3
"""
作业陪伴系统打包脚本
用于将 PyQt6 客户端打包为 Windows EXE

使用方法:
    python build_client.py          # 清理并打包
    python build_client.py clean    # 仅清理
    python build_client.py build    # 仅打包
"""

import sys
import os
import shutil
from pathlib import Path

# 确保使用当前目录
os.chdir(Path(__file__).parent)

def clean():
    """清理之前的构建"""
    print("[清理] 移除旧的构建文件...")

    dirs_to_clean = ['build', 'dist']
    for d in dirs_to_clean:
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"  - 已删除 {d}/")

    # 清理 spec 文件的额外文件
    for f in Path('.').glob('*.spec'):
        if f.name != 'homework_accompany.spec':
            f.unlink()
            print(f"  - 已删除 {f.name}")

    print("[清理] 完成！")


def build():
    """执行打包"""
    print("[打包] 开始打包作业陪伴系统...")
    print("=" * 50)

    # 检查 spec 文件
    spec_file = Path('homework_accompany.spec')
    if not spec_file.exists():
        print("[错误] 找不到 homework_accompany.spec 文件！")
        print("请确保在 client/ 目录下运行此脚本。")
        return False

    # 检查 PyInstaller
    try:
        import PyInstaller
        print(f"[检查] PyInstaller 版本: {PyInstaller.__version__}")
    except ImportError:
        print("[错误] PyInstaller 未安装！")
        print("请运行: pip install pyinstaller")
        return False

    # 执行打包
    print("\n[打包] 正在打包（这可能需要 5-15 分钟）...")
    print("[提示] 包体积约 6GB，包含 PyTorch、MediaPipe、YOLO 等依赖")
    print()

    import PyInstaller.__main__

    PyInstaller.__main__.run([
        'homework_accompany.spec',
        '--clean',
    ])

    print()
    print("=" * 50)

    # 显示结果
    output_dir = Path('dist') / 'HomeworkAccompany'
    if output_dir.exists():
        exe_file = output_dir / 'HomeworkAccompany.exe'
        if exe_file.exists():
            exe_size = exe_file.stat().st_size / (1024 * 1024)
            total_size = sum(f.stat().st_size for f in output_dir.rglob('*') if f.is_file())
            total_size_gb = total_size / (1024 * 1024 * 1024)

            print("[成功] 打包完成！")
            print(f"  - 主程序: {exe_file} ({exe_size:.1f} MB)")
            print(f"  - 总大小: {total_size_gb:.2f} GB")
            print()
            print("分发方式:")
            print(f"  1. 将 dist/HomeworkAccompany/ 整个目录复制给学生")
            print(f"  2. 或使用 --onefile 选项打包成单一 EXE（但会更大更慢）")
            return True
    else:
        print("[错误] 打包失败，输出目录不存在。")
        return False


def main():
    """主函数"""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == 'clean':
            clean()
        elif command == 'build':
            build()
        else:
            print(f"未知命令: {command}")
            print("可用命令: clean, build")
    else:
        # 默认：清理 + 打包
        clean()
        print()
        build()


if __name__ == '__main__':
    main()
