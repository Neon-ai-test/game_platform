# 项目目录结构

本文档说明游戏平台的完整目录结构。

## 当前目录结构

```
Game/
├── .venv/                      # Python虚拟环境（不提交到Git）
├── platform/                   # 平台核心代码
│   ├── __init__.py
│   ├── core/                   # 核心功能模块
│   │   ├── __init__.py
│   │   ├── base_game.py       # 游戏基类（待实现）
│   │   ├── game_interface.py  # 游戏接口（待实现）
│   │   ├── game_manager.py    # 游戏管理器（待实现）
│   │   ├── config.py          # 配置管理（待实现）
│   │   └── database.py        # 数据库管理（待实现）
│   ├── ui/                     # 用户界面模块
│   │   ├── __init__.py
│   │   ├── button.py          # 按钮组件（待实现）
│   │   └── main_menu.py       # 主菜单（待实现）
│   └── assets/                 # 平台资源
│       ├── .gitkeep
│       ├── images/            # 平台图片（待添加）
│       ├── fonts/             # 字体文件（待添加）
│       └── sounds/            # 平台音效（待添加）
│
├── games/                      # 游戏目录
│   ├── __init__.py
│   └── gomoku/                # 五子棋游戏（待实现）
│       ├── __init__.py
│       ├── gomoku_game.py     # 游戏逻辑
│       ├── main.py            # 游戏入口
│       └── assets/            # 游戏资源
│           ├── music/         # 背景音乐
│           ├── sounds/        # 音效
│           └── images/        # 图片素材
│
├── data/                       # 数据目录
│   ├── .gitkeep
│   └── platform.db            # 数据库文件（运行时生成）
│
├── docs/                       # 文档目录
│   ├── README.md              # 文档索引
│   ├── DATABASE_SCHEMA.md     # 数据库设计文档
│   ├── GAME_DEVELOPMENT.md    # 游戏开发指南
│   └── PACKAGING.md           # 打包部署指南
│
├── build/                      # 打包临时文件（不提交）
├── dist/                       # 打包输出目录（不提交）
│
├── .gitignore                  # Git忽略文件
├── .plan.md                    # 开发计划（自动生成）
├── README.md                   # 项目说明文档
├── PROJECT_STRUCTURE.md        # 本文件
├── requirements.txt            # Python依赖
└── main.py                     # 主程序入口（待实现）
```

## 目录说明

### 核心目录

#### `platform/` - 平台核心代码
- **core/**: 核心功能模块
  - `base_game.py`: BaseGame基类，所有游戏继承此类
  - `game_interface.py`: GameInterface接口定义
  - `game_manager.py`: 游戏发现、加载和管理
  - `config.py`: 平台配置管理
  - `database.py`: SQLite数据库操作

- **ui/**: 用户界面模块
  - `button.py`: 按钮UI组件
  - `main_menu.py`: 主菜单界面

- **assets/**: 平台专用资源
  - `images/`: UI图片、图标等
  - `fonts/`: 字体文件
  - `sounds/`: 平台音效

#### `games/` - 游戏目录
每个游戏独立一个文件夹，包含：
- 游戏逻辑代码
- 独立的assets资源目录
- 游戏元数据配置

示例结构：
```
games/
└── game_name/
    ├── __init__.py
    ├── game_name_game.py    # 游戏类
    ├── main.py              # 可选入口
    └── assets/              # 游戏资源
        ├── music/           # MP3/OGG
        ├── sounds/          # WAV
        └── images/          # PNG/JPG
```

#### `data/` - 数据目录
存储运行时生成的数据：
- `platform.db`: SQLite数据库文件
- 其他持久化数据

#### `docs/` - 文档目录
- `DATABASE_SCHEMA.md`: 数据库设计
- `GAME_DEVELOPMENT.md`: 游戏开发指南
- `PACKAGING.md`: 打包说明
- 其他技术文档

### 配置文件

- **`.gitignore`**: Git版本控制忽略规则
- **`requirements.txt`**: Python依赖包列表
- **`README.md`**: 项目主文档
- **`main.py`**: 程序入口点

## 开发阶段

### 阶段一：平台开发（当前）

需要实现的核心文件：
- [ ] `platform/core/database.py`
- [ ] `platform/core/config.py`
- [ ] `platform/core/game_interface.py`
- [ ] `platform/core/base_game.py`
- [ ] `platform/core/game_manager.py`
- [ ] `platform/ui/button.py`
- [ ] `platform/ui/main_menu.py`
- [ ] `main.py`

### 阶段二：游戏开发（待平台测试通过）

需要实现的游戏：
- [ ] `games/gomoku/` - 五子棋示例游戏

## 资源分离原则

### 平台资源
位置：`platform/assets/`
用途：平台UI、菜单、通用组件

### 游戏资源
位置：`games/{game_name}/assets/`
用途：游戏专用音乐、音效、图片

**严格分离**：游戏不能访问平台资源，平台不能访问游戏资源。

## 数据存储

### 平台设置
- 存储在：`data/platform.db` 的 `platform_settings` 表
- 内容：窗口大小、音量设置等

### 游戏数据
- 存储在：`data/platform.db` 的 `game_data` 表
- 内容：游戏进度、分数、统计数据等

## 打包后结构

### 单文件模式
```
游戏平台.exe
data/
games/
```

### 目录模式
```
游戏平台/
├── 游戏平台.exe
├── platform/
├── games/
├── data/
└── （依赖文件）
```

## 注意事项

1. **不要提交到Git的目录**：
   - `.venv/` - 虚拟环境
   - `__pycache__/` - Python缓存
   - `build/`, `dist/` - 打包临时文件
   - `data/*.db` - 数据库文件

2. **必须提交的文件**：
   - 所有源代码
   - 文档文件
   - `.gitkeep` 保持空目录
   - 配置文件

3. **资源文件**：
   - 游戏资源需自行准备
   - 平台资源在开发时添加
   - 使用免费资源需注明来源

## 扩展建议

未来可以添加的目录：
- `tests/` - 单元测试
- `tools/` - 开发工具脚本
- `locales/` - 多语言支持
- `themes/` - UI主题

