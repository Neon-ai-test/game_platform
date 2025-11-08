# 打包部署指南

## 概述

本文档说明如何将游戏平台打包为Windows可执行文件。

## 准备工作

### 1. 安装PyInstaller

```bash
pip install pyinstaller
```

### 2. 确保依赖完整

```bash
pip install -r requirements.txt
```

## 打包方法

### 方法一：命令行打包（推荐）

#### 基础打包

```bash
pyinstaller --name="游戏平台" --windowed main.py
```

参数说明：
- `--name="游戏平台"`: 设置可执行文件名称
- `--windowed`: 无控制台窗口（GUI应用）
- `main.py`: 主程序入口

#### 单文件打包

```bash
pyinstaller --name="游戏平台" --windowed --onefile main.py
```

参数说明：
- `--onefile`: 打包为单个exe文件

#### 完整打包（推荐用于发布）

```bash
pyinstaller --name="游戏平台" ^
    --windowed ^
    --onefile ^
    --icon=platform/assets/images/icon.ico ^
    --add-data="platform;platform" ^
    --add-data="games;games" ^
    --add-data="data;data" ^
    main.py
```

参数说明：
- `--icon`: 设置程序图标（需要ICO格式）
- `--add-data`: 添加资源文件（格式：源路径;目标路径）
- `^`: Windows命令行续行符

### 方法二：使用spec文件

1. **生成spec文件**

```bash
pyi-makespec --name="游戏平台" --windowed main.py
```

2. **编辑 游戏平台.spec 文件**

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('platform', 'platform'),
        ('games', 'games'),
        ('data', 'data'),
    ],
    hiddenimports=[],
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='游戏平台',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='platform/assets/images/icon.ico'  # 如果有图标
)
```

3. **使用spec文件打包**

```bash
pyinstaller 游戏平台.spec
```

## 打包后目录结构

### 单文件模式（--onefile）

```
dist/
└── 游戏平台.exe  # 单个可执行文件
```

用户需要手动创建以下目录（或程序自动创建）：
```
游戏平台.exe
data/          # 数据库文件
games/         # 游戏文件夹（需要手动复制）
```

### 目录模式（默认）

```
dist/
└── 游戏平台/
    ├── 游戏平台.exe
    ├── platform/      # 平台文件
    ├── games/         # 游戏文件
    ├── data/          # 数据目录
    └── ...（其他依赖文件）
```

## 发布准备

### 1. 创建发布包

```
游戏平台_v1.0/
├── 游戏平台.exe
├── data/              # 空目录（用于存储数据库）
├── games/             # 包含示例游戏
│   └── gomoku/
├── README.txt         # 使用说明
└── LICENSE.txt        # 许可证
```

### 2. 编写README.txt

```text
游戏平台 v1.0

## 使用说明

1. 双击"游戏平台.exe"启动程序
2. 在主菜单选择要玩的游戏
3. 游戏数据自动保存在data目录

## 系统要求

- Windows 10/11
- 最小分辨率：1024×768

## 添加游戏

将新游戏文件夹放入games目录，重启平台即可。

## 卸载

直接删除整个文件夹即可，不会留下任何系统文件。

## 联系方式

官网：...
邮箱：...
```

### 3. 压缩打包

使用7-Zip或WinRAR压缩为：
- `游戏平台_v1.0.zip`
- `游戏平台_v1.0.7z`

## 常见问题

### Q: 打包后程序启动失败？

A: 检查以下事项：
1. 是否使用了`--windowed`参数（隐藏控制台可能看不到错误）
2. 先不用`--onefile`测试，查看详细错误信息
3. 检查资源文件是否正确添加（`--add-data`）

### Q: 如何减小exe文件大小？

A: 
1. 使用虚拟环境打包（只包含必需的依赖）
2. 使用UPX压缩：`--upx-dir=<upx路径>`
3. 排除不需要的模块：`--exclude-module=<模块名>`

### Q: 如何添加程序图标？

A:
1. 准备ICO格式图标（推荐256×256）
2. 使用参数：`--icon=path/to/icon.ico`
3. 在线转换工具：[ConvertICO](https://convertio.co/zh/png-ico/)

### Q: 打包后如何调试？

A:
1. 暂时移除`--windowed`参数，查看控制台输出
2. 在代码中添加日志文件输出
3. 使用try-except捕获异常并记录

### Q: 为什么打包后pygame音乐无法播放？

A: 确保音频文件在打包时被包含：
```bash
--add-data="games/*/assets/music;games/gomoku/assets/music"
```

## 高级优化

### 1. 使用虚拟环境打包

```bash
# 创建干净的虚拟环境
python -m venv pack_env
pack_env\Scripts\activate

# 只安装必需的依赖
pip install pygame-ce==2.5.6

# 打包
pyinstaller --name="游戏平台" --windowed --onefile main.py
```

### 2. 多版本管理

为不同版本创建不同的spec文件：
- `游戏平台_release.spec` - 发布版本（优化）
- `游戏平台_debug.spec` - 调试版本（带控制台）

### 3. 自动化打包脚本

创建 `build.bat`：

```batch
@echo off
echo 开始打包游戏平台...

REM 清理旧文件
rmdir /s /q build dist

REM 打包
pyinstaller --name="游戏平台" ^
    --windowed ^
    --onefile ^
    --add-data="platform;platform" ^
    --add-data="games;games" ^
    main.py

echo 打包完成！
pause
```

## 发布检查清单

- [ ] 在干净的Windows系统上测试
- [ ] 检查所有游戏是否能正常运行
- [ ] 验证数据库读写功能
- [ ] 测试窗口缩放和最大化
- [ ] 检查音频是否正常播放
- [ ] 确认退出后数据是否保存
- [ ] 编写完整的README
- [ ] 添加版本号和更新日志

