# 打包研究资料

## 1. PyInstaller 关键配置

### 1.1 核心参数
```bash
pyinstaller [options] script.py
```

| 参数 | 说明 |
|------|------|
| `--onefile` | 打包成单一exe |
| `--onedir` | 打包成目录+exe |
| `--windowed` | 无控制台窗口 |
| `--console` | 有控制台窗口 |
| `--icon=xxx.ico` | 应用图标 |
| `--add-data src;dest` | 附加数据文件 |
| `--add-binary src;dest` | 附加二进制文件 |
| `--hidden-import=xxx` | 隐藏导入 |
| `--collect-all=xxx` | 收集所有子模块 |
| `--exclude-module=xxx` | 排除模块 |

### 1.2 spec 文件关键配置
```python
a = Analysis(
    ['run_client.py'],
    pathex=[],
    binaries=[],  # 二进制文件（dll, so）
    datas=[       # 数据文件
        ('models', 'models'),
        ('assets', 'assets'),
    ],
    hiddenimports=[
        'PyQt6',
        'cv2',
        'numpy',
        'mediapipe',
        'ultralytics',
        'torch',
        'torchvision',
    ],
)
```

### 1.3 运行时路径处理
```python
import sys
from pathlib import Path

def resource_path(relative_path):
    """获取资源文件的绝对路径"""
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 创建的临时目录
        base_path = sys._MEIPASS
    else:
        # 开发环境
        base_path = Path(__file__).parent
    return base_path / relative_path
```

---

## 2. 关键依赖打包策略

### 2.1 PyTorch
**挑战**: torch 包非常大（~1.5GB），且包含复杂依赖

**策略**:
1. 使用 CPU-only 版本（torch+cpu）
2. 使用 `collect_submodules` 收集所有必要模块
3. 排除不必要的模块

```python
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

hiddenimports = collect_submodules('torch')
hiddenimports += collect_submodules('torchvision')
datas = collect_data_files('torch')
datas += collect_data_files('torchvision')
```

### 2.2 MediaPipe
**挑战**: 包含 C++ 原生库，需要正确的 hidden imports

**策略**:
```python
hiddenimports += [
    'mediapipe',
    'mediapipe.python._framework_bindings',
    'mediapipe.tasks.python.vision',
    'mediapipe.modules',
]
```

### 2.3 OpenCV
**挑战**: 包含原生库依赖

**策略**:
```python
hiddenimports += [
    'cv2',
    'cv2.cv2',
    'numpy.core',
    'numpy.core.multiarray',
]
```

### 2.4 PyQt6
**挑战**: 需要 Qt 运行时库

**策略**:
```python
# 通常 PyInstaller 能自动检测
hiddenimports += [
    'PyQt6',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
]
```

---

## 3. 资源文件处理

### 3.1 YOLO 模型
```python
# 方式1: 通过 datas 包含
datas=[('models', 'models')]

# 方式2: 运行时动态下载
from ultralytics import YOLO
model = YOLO('yolo_stationery.pt')  # 自动下载
```

### 3.2 声音文件
```python
datas=[('assets', 'assets')]

# 播放时获取正确路径
import sys
if hasattr(sys, '_MEIPASS'):
    base_path = sys._MEIPASS
else:
    base_path = Path(__file__).parent.parent
sound_path = base_path / 'assets' / 'sounds' / 'alert.mp3'
```

---

## 4. 性能优化

### 4.1 减小体积
1. **使用 UPX 压缩**: `--upx=/path/to/upx`
2. **排除不必要模块**:
   ```bash
   --exclude-module=matplotlib
   --exclude-module=scipy
   --exclude-module=pandas
   ```
3. **使用 torch CPU-only**:
   ```
   pip install torch torchvision +cpu
   ```

### 4.2 启动优化
1. **延迟加载**: 避免在启动时加载所有模块
2. **进度条**: 显示加载进度，提升用户体验

---

## 5. 参考资料

### 5.1 PyInstaller 文档
- 官方文档: https://pyinstaller.org/en/stable/
- 常见问题: https://pyinstaller.org/en/stable/FAQ.html

### 5.2 PyTorch 打包
- https://github.com/pyinstaller/pyinstaller/issues/4311
- https://github.com/pyinstaller/pyinstaller/issues/5331

### 5.3 MediaPipe 打包
- https://github.com/google/mediapipe/issues
- https://github.com/pyinstaller/pyinstaller/issues/3769

---

## 6. 备选方案

### 6.1 Nuitka
另一个 Python 打包工具，比 PyInstaller 更快的编译方式
```bash
pip install nuitka
nuitka --standalone --onefile run_client.py
```

### 6.2 cx_Freeze
```bash
pip install cx_Freeze
```

### 6.3 PyOxidizer
Rust 实现的 Python 打包工具

---

## 7. 测试策略

### 7.1 基础测试
```bash
dist/HomeworkAccompany.exe
```

### 7.2 日志测试
创建日志文件查看错误：
```python
import logging
logging.basicConfig(filename='error.log', level=logging.DEBUG)
```

### 7.3 断点测试
在关键位置添加打印语句：
```python
print(f"[DEBUG] Loading module: {__name__}", file=sys.stderr)
```
