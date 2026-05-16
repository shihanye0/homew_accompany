"""
资源路径管理模块 - 处理打包后的资源路径
"""

import sys
from pathlib import Path


def get_bundle_path():
    """
    获取 PyInstaller 打包后的资源根目录

    Returns:
        Path: 资源文件所在的根目录
              - 打包后: sys._MEIPASS 指向的临时目录
              - 开发时: 项目根目录 (client/)
    """
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后的临时目录
        return Path(sys._MEIPASS)
    else:
        # 开发环境: 返回项目根目录
        # 这个文件在 client/src/utils/ 下
        return Path(__file__).parent.parent.parent


def get_models_dir():
    """
    获取模型文件目录

    Returns:
        Path: models 目录路径
    """
    bundle_path = get_bundle_path()

    if hasattr(sys, '_MEIPASS'):
        # 打包后: models 在 _MEIPASS 下
        return bundle_path / 'models'
    else:
        # 开发环境: models 在 client/models/
        return bundle_path / 'models'


def get_assets_dir():
    """
    获取资源文件目录

    Returns:
        Path: assets 目录路径
    """
    bundle_path = get_bundle_path()

    if hasattr(sys, '_MEIPASS'):
        # 打包后: assets 在 _MEIPASS 下
        return bundle_path / 'assets'
    else:
        # 开发环境: assets 在 client/assets/
        return bundle_path / 'assets'


def get_sounds_dir():
    """
    获取声音文件目录

    Returns:
        Path: sounds 目录路径
    """
    return get_assets_dir() / 'sounds'


def is_bundled():
    """
    检查是否在打包环境中运行

    Returns:
        bool: True 如果在打包后运行
    """
    return hasattr(sys, '_MEIPASS')
