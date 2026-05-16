# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

block_cipher = None

# 获取项目根目录
project_root = Path(SPECPATH).parent

# 收集 torch 相关模块
torch_hidden = collect_submodules('torch')
torchvision_hidden = collect_submodules('torchvision')
torch_data = collect_data_files('torch')
torchvision_data = collect_data_files('torchvision')

# 收集 mediapipe 相关模块
try:
    mediapipe_hidden = collect_submodules('mediapipe')
except:
    mediapipe_hidden = [
        'mediapipe',
        'mediapipe.python',
        'mediapipe.python._framework_bindings',
        'mediapipe.tasks',
        'mediapipe.tasks.python',
        'mediapipe.tasks.python.vision',
        'mediapipe.modules',
    ]

a = Analysis(
    ['run_client.py'],
    pathex=[
        str(project_root),
        str(project_root / 'src'),
    ],
    binaries=[],
    datas=[
        # YOLO 模型文件
        ('models', 'models'),
        # 资源文件
        ('assets', 'assets'),
    ] + torch_data + torchvision_data,
    hiddenimports=[
        # PyQt6 核心模块
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'PyQt6.sip',

        # OpenCV
        'cv2',
        'cv2.cv2',

        # NumPy
        'numpy',
        'numpy.core',
        'numpy.core.multiarray',
        'numpy._utils',
        'numpy.linalg',
        'numpy.fft',

        # MediaPipe
        'mediapipe',
        'mediapipe.python',
        'mediapipe.python._framework_bindings',
        'mediapipe.tasks',
        'mediapipe.tasks.python',
        'mediapipe.tasks.python.vision',
        'mediapipe.tasks.python.vision.core',
        'mediapipe.tasks.python.vision.image_segmenter',
        'mediapipe.tasks.python.vision.object_detector',
        'mediapipe.tasks.python.components.containers',
        'mediapipe.tasks.python.components.processors',
        'mediapipe.tasks.python.detectors',
        'mediapipe.tasks.python.text',
        'mediapipe.tasks.python.audio',
        'mediapipe.tasks.python.llm_inference',
        'mediapipe.modules',
        'mediapipe.modules.face_detection',
        'mediapipe.modules.face_mesh',
        'mediapipe.modules.pose_detection',
        'mediapipe.modules.pose_landmarker',
        'mediapipe.modules.holistic_landmarker',
        'mediapipe.modules.object_detector',
        'mediapipe.modules.selfie_segmentation',
        'mediapipe.framework.tool',
        'mediapipe.framework.formats',
        'mediapipe.framework.formats.collection',
        'mediapipe.util',
        'mediapipe.python._framework_bindings',
        'mediapipe.python._framework_bindings._tensor_containers',

        # Ultralytics (YOLO)
        'ultralytics',
        'ultralytics.nn',
        'ultralytics.nn.tasks',
        'ultralytics.nn.modules',
        'ultralytics.nn.modules.blocks',
        'ultralytics.nn.modules.head',
        'ultralytics.nn.modules.conv',
        'ultralytics.models',
        'ultralytics.models.yolo',
        'ultralytics.models.yolo.detect',
        'ultralytics.models.yolo.segment',
        'ultralytics.models.yolo.pose',
        'ultralytics.models.yolo.classify',
        'ultralytics.utils',
        'ultralytics.utils.loss',
        'ultralytics.utils.ops',
        'ultralytics.utils.checks',
        'ultralytics.utils.downloads',
        'ultralytics.utils.files',
        'ultralytics.solutions',
        'ultralytics.data',
        'ultralytics.data.augment',
        'ultralytics.data.utils',
        'ultralytics.engine',
        'ultralytics.engine.model',
        'ultralytics.engine.predictor',
        'ultralytics.engine.trainer',

        # Torch (collected)
    ] + torch_hidden + torchvision_hidden + mediapipe_hidden,
    hookspath=[],
    hooksconfig={
        'torch': {
            'exclusive': False,
        },
    },
    runtime_hooks=[],
    excludes=[
        # 排除不需要的模块（减小体积）
        'matplotlib',
        'matplotlib.backends',
        'matplotlib.backends.backend_qt5agg',
        'scipy',
        'scipy.signal',
        'scipy.optimize',
        'scipy.integrate',
        'pandas',
        'IPython',
        'notebook',
        'jupyter',
        'tkinter',
        'test',
        'unittest',
        'pytest',
        'pytest',
        'PIL.ImageFont',
        # 排除 PyQt5（只使用 PyQt6）
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.sip',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='HomeworkAccompany',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # 禁用 UPX（解决 DLL 加载问题）
    console=False,  # 无控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='assets/icon.ico',  # 如果有图标可以启用
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[
        'torch',
        'torchvision',
    ],
    name='HomeworkAccompany',
)
