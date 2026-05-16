# 作业陪伴系统打包成 EXE 实现计划

**目标：** 将作业陪伴系统（客户端）打包为独立的 Windows 可执行文件（exe）

**架构概述：** PyInstaller 打包 PyQt6 + MediaPipe + YOLO 客户端应用，包含模型文件和资源文件

**技术栈：** PyInstaller + PyQt6 + MediaPipe + Ultralytics YOLO + Torch

---

## 一、系统组件分析

### 1.1 客户端结构
```
client/
├── run_client.py          # 入口脚本
├── src/                   # 源代码目录
│   ├── main.py           # 主程序入口
│   ├── api/              # HTTP客户端
│   ├── ui/               # PyQt6界面
│   ├── core/             # 核心检测模块
│   ├── data/             # 数据管理
│   └── utils/            # 工具函数
├── models/               # YOLO模型文件
│   ├── yolo_stationery.pt        (~6MB)
│   └── yolo_stationery_5class.pt (~6MB)
├── assets/               # 资源文件
│   └── sounds/           # 音频文件
└── requirements.txt      # 依赖列表
```

### 1.2 核心依赖
| 依赖 | 版本 | 打包挑战 | 解决方案 |
|------|------|----------|----------|
| PyQt6 | 6.7.1 | 需要Qt运行时 | --add-binary |
| MediaPipe | 0.10.14 | 原生库、GPU支持 | --hidden-import |
| ultralytics | 8.0.196 | 依赖torch | 单独处理torch |
| torch | 2.0.1 | 非常大(~1.5GB) | PyInstaller hooks |
| opencv-python | 4.10.0 | 原生库 | --opencv-python |
| pyttsx3 | 2.90 | TTS引擎 | 虚拟引擎fallback |
| reportlab | 4.0+ | 需要字体 | 包含字体文件 |

### 1.3 特殊文件处理
- **YOLO模型文件**：需要通过 `Analysis` 或 `--add-data` 包含
- **声音文件**：通过 `--add-data` 包含
- **字体文件**：reportlab需要系统字体或包含自定义字体

---

## 二、打包阶段计划

### Phase 1: 基础打包环境准备
- [ ] **Task 1.1**: 安装 PyInstaller
- [ ] **Task 1.2**: 创建基础 spec 文件
- [ ] **Task 1.3**: 测试基础打包（无torch）

### Phase 2: 复杂依赖处理
- [ ] **Task 2.1**: 配置 PyTorch hooks
- [ ] **Task 2.2**: 配置 MediaPipe 处理
- [ ] **Task 2.3**: 配置 OpenCV 处理

### Phase 3: 资源文件打包
- [ ] **Task 3.1**: 包含 YOLO 模型文件
- [ ] **Task 3.2**: 包含声音资源
- [ ] **Task 3.3**: 配置字体文件

### Phase 4: 测试与优化
- [ ] **Task 4.1**: 基础功能测试
- [ ] **Task 4.2**: 相机功能测试
- [ ] **Task 4.3**: YOLO 检测测试
- [ ] **Task 4.4**: 性能优化（文件大小）

### Phase 5: 打包脚本封装
- [ ] **Task 5.1**: 创建 build_client.py 脚本
- [ ] **Task 5.2**: 创建一键打包脚本
- [ ] **Task 5.3**: 创建分发包

---

## 三、详细任务清单

### Task 1.1: 安装 PyInstaller
**步骤 1: 安装 PyInstaller**
```bash
pip install pyinstaller
```

**步骤 2: 验证安装**
```bash
pyinstaller --version
```
Expected: 6.x.x

---

### Task 1.2: 创建基础 spec 文件
**文件**: `client/homework_accompany.spec`

**步骤 1: 创建 spec 文件**
```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['run_client.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('models', 'models'),
        ('assets', 'assets'),
    ],
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'mediapipe',
        'cv2',
        'numpy',
        'ultralytics',
        'torch',
        'torchvision',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    upx=True,
    console=False,  # 无控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',  # 如果有图标
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='HomeworkAccompany',
)
```

**步骤 2: 验证 spec 文件**
```bash
cd client
pyinstaller homework_accompany.spec --clean
```

Expected: 在 `client/dist/HomeworkAccompany/` 目录生成 exe

---

### Task 1.3: 测试基础打包
**步骤 1: 运行打包**
```bash
cd client
pyinstaller homework_accompany.spec
```

**步骤 2: 检查输出**
```bash
ls -la dist/HomeworkAccompany/
```
Expected: 包含 .exe 和依赖文件

**步骤 3: 测试运行**
```bash
dist/HomeworkAccompany/HomeworkAccompany.exe
```
Expected: 应用启动（可能缺少某些依赖）

---

### Task 2.1: 配置 PyTorch Hooks
**问题**: torch 和 torchvision 打包困难，需要 hooks

**步骤 1: 创建 torch hook 文件**
`client/hooks/hook-torch.py`:
```python
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# 收集 torch 子模块
hiddenimports = collect_submodules('torch')

# 收集 torch 数据文件
datas = collect_data_files('torch')
```

**步骤 2: 更新 spec 文件**
```python
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

hiddenimports = collect_submodules('torch') + collect_submodules('torchvision')
datas += collect_data_files('torch')
datas += collect_data_files('torchvision')
```

---

### Task 2.2: 配置 MediaPipe 处理
**问题**: MediaPipe 需要特殊的 hidden imports

**步骤 1: 添加 MediaPipe hidden imports**
```python
hiddenimports += [
    'mediapipe',
    'mediapipe.python',
    'mediapipe.python._framework_bindings',
    'mediapipe.tasks',
    'mediapipe.tasks.python',
    'mediapipe.tasks.python.vision',
    'mediapipe.modules',
    'mediapipe.modules.face_detection',
    'mediapipe.modules.face_mesh',
    'mediapipe.modules.pose_detection',
    'mediapipe.modules.pose_landmarker',
    'mediapipe.modules.holistic_landmarker',
]
```

**步骤 2: 配置 OpenCV hidden imports**
```python
hiddenimports += [
    'cv2',
    'cv2.cv2',
    'numpy',
    'numpy.core',
    'numpy.core.multiarray',
]
```

---

### Task 3.1: 包含 YOLO 模型文件
**问题**: YOLO 模型需要在运行时访问

**步骤 1: 修改模型加载路径**
在 `client/src/core/object_detector.py` 中，确保模型路径正确：
```python
import sys
from pathlib import Path

# 打包后获取正确路径
def get_model_path(model_name):
    if getattr(sys, 'frozen', False):
        # 打包后的路径
        base_path = sys._MEIPASS
    else:
        # 开发环境路径
        base_path = Path(__file__).parent.parent
    return base_path / 'models' / model_name
```

**步骤 2: 更新 spec datas**
```python
datas=[
    ('models', 'models'),
    ('assets', 'assets'),
    # 添加其他必要资源
],
```

---

### Task 3.2: 包含声音资源
**步骤 1: 确认声音文件位置**
```bash
ls -la client/assets/sounds/
```

**步骤 2: 确保 spec 包含 assets**
```python
datas=[
    ('assets', 'assets'),
],
```

---

### Task 3.3: 配置字体文件
**问题**: reportlab 需要字体支持

**步骤 1: 创建字体 hook**
`client/hooks/hook-reportlab.py`:
```python
from PyInstaller.utils.hooks import collect_data_files
datas = collect_data_files('reportlab')
```

**步骤 2: 添加备用字体**
使用系统内置字体或包含开源字体（如 NotoSans）

---

### Task 4.1: 基础功能测试
**步骤 1: 启动打包后的应用**
```bash
dist/HomeworkAccompany/HomeworkAccompany.exe
```

**步骤 2: 检查日志**
查看是否有 ImportError 或 ModuleNotFoundError

---

### Task 4.2: 相机功能测试
**步骤 1: 测试相机启动**
- 尝试开始学习会话
- 观察摄像头是否正常工作

**步骤 2: 检查 MediaPipe 错误**
如果有 `MediaPipe initialization error`，可能需要额外的 hidden imports

---

### Task 4.3: YOLO 检测测试
**步骤 1: 测试目标检测**
- 进入学习模式
- 观察是否有文具检测

**步骤 2: 检查模型加载**
确保 YOLO 模型正确加载

---

### Task 4.4: 性能优化（文件大小）
**问题**: torch + torchvision 会让包体积非常大（可能 > 2GB）

**解决方案**:
1. 使用 torch 的 CPU-only 版本
2. 排除不必要的模块
3. 使用 UPX 压缩

**步骤 1: 修改 requirements.txt**
```
# CPU-only torch（减小体积）
torch==2.0.1+cpu -f https://download.pytorch.org/whl/torch_stable.html
torchvision==0.15.2+cpu -f https://download.pytorch.org/whl/torch_stable.html
```

**步骤 2: 更新 spec 的 excludes**
```python
excludes=[
    'matplotlib',
    'scipy',
    'pandas',
    'tkinter',  # 不需要
]
```

---

### Task 5.1: 创建 build_client.py 脚本
**文件**: `client/build_client.py`

```python
#!/usr/bin/env python3
"""
作业陪伴系统打包脚本
"""
import PyInstaller.__main__
import os
import shutil
from pathlib import Path

def clean():
    """清理之前的构建"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for d in dirs_to_clean:
        if os.path.exists(d):
            shutil.rmtree(d)
    # 清理 spec 文件的额外文件
    for f in Path('.').glob('*.spec'):
        f.unlink()

def build():
    """执行打包"""
    PyInstaller.__main__.run([
        'run_client.py',
        '--name=HomeworkAccompany',
        '--onefile',  # 单一exe文件
        '--windowed',  # 无控制台
        '--icon=assets/icon.ico',
        '--add-data=models;models',
        '--add-data=assets;assets',
        '--hidden-import=PyQt6',
        '--hidden-import=mediapipe',
        '--hidden-import=cv2',
        '--hidden-import=numpy',
        '--hidden-import=ultralytics',
        '--hidden-import=torch',
        '--hidden-import=torchvision',
        '--collect-all=torch',
        '--collect-all=torchvision',
        '--exclude-module=matplotlib',
        '--exclude-module=scipy',
        '--clean',
    ])

if __name__ == '__main__':
    print("开始打包作业陪伴系统...")
    clean()
    build()
    print("打包完成！输出目录: dist/")
```

---

### Task 5.2: 创建一键打包脚本
**文件**: `client/一键打包.bat`

```batch
@echo off
echo =========================================
echo   作业陪伴系统 - 一键打包工具
echo =========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

:: 检查 PyInstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 PyInstaller...
    pip install pyinstaller
)

:: 执行打包
echo [步骤 1/3] 清理旧文件...
python build_client.py clean

echo [步骤 2/3] 执行打包（这可能需要几分钟）...
python build_client.py build

echo [步骤 3/3] 打包完成！
echo.
echo =========================================
echo   打包完成！
echo   输出位置: dist\HomeworkAccompany.exe
echo =========================================

pause
```

---

### Task 5.3: 创建分发包
**步骤 1: 创建分发目录结构**
```
release/
├── HomeworkAccompany.exe      # 主程序
├── README.txt                  # 使用说明
├── 依赖说明.txt                # 依赖说明
└── 版本信息.txt                # 版本信息
```

**步骤 2: 创建 README**
```
作业陪伴系统 客户端
==================

版本: 1.0.0
发布日期: 2026-04-20

系统要求:
- Windows 10/11 (64位)
- 摄像头
- 内存: 4GB+
- 硬盘: 3GB+ 可用空间

使用方法:
1. 运行 HomeworkAccompany.exe
2. 登录或注册账号
3. 开始学习会话

注意事项:
- 首次运行可能需要几秒钟加载
- 请确保摄像头已连接
- 如遇问题，请查看日志文件

技术支持: 联系系统管理员
```

---

## 四、关键文件列表

| 文件 | 用途 | 创建/修改 |
|------|------|----------|
| `client/homework_accompany.spec` | PyInstaller 配置 | 创建 |
| `client/build_client.py` | 打包脚本 | 创建 |
| `client/一键打包.bat` | Windows 一键打包 | 创建 |
| `client/hooks/hook-torch.py` | Torch hook | 创建 |
| `client/hooks/hook-reportlab.py` | Reportlab hook | 创建 |
| `client/src/core/object_detector.py` | 模型路径修复 | 修改 |
| `client/release/` | 发布目录 | 创建 |
| `client/release/README.txt` | 使用说明 | 创建 |

---

## 五、可能遇到的问题与解决

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 打包后无法运行 | 缺少 hidden imports | 添加 `--hidden-import` |
| 摄像头不工作 | OpenCV 依赖缺失 | 添加 `cv2` hidden imports |
| YOLO 模型加载失败 | 模型路径问题 | 使用 `sys._MEIPASS` 获取路径 |
| 体积过大 (>2GB) | torch 太大 | 使用 CPU-only 版本 + excludes |
| MediaPipe 错误 | 原生库缺失 | 添加 `--collect-all=mediapipe` |
| 音频播放失败 | 缺少音频文件 | 确保 `assets/sounds/` 已包含 |

---

## 六、验证方式

### 6.1 打包验证
```bash
cd client
pyinstaller homework_accompany.spec --clean
```

### 6.2 功能验证
1. 双击 `dist/HomeworkAccompany/HomeworkAccompany.exe`
2. 观察应用是否正常启动
3. 尝试登录功能
4. 尝试启动学习会话
5. 观察摄像头是否工作
6. 观察是否有 YOLO 检测结果

### 6.3 打包大小目标
- 目标大小: < 2GB
- 理想大小: < 1GB
- 使用 torch CPU-only 可显著减小体积

---

## 七、下一步

1. 先在本地测试基础打包（Task 1.x）
2. 逐步解决依赖问题（Task 2.x）
3. 确保资源文件正确打包（Task 3.x）
4. 测试所有功能（Task 4.x）
5. 创建一键打包脚本（Task 5.x）

**预计时间**: 2-4 小时（取决于依赖问题的复杂程度）
