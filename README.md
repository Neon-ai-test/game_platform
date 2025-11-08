# 游戏平台项目说明文档

## 目录
1. [项目概述](#项目概述)
2. [系统架构](#系统架构)
3. [核心功能](#核心功能)
4. [安装与运行](#安装与运行)
5. [开发指南](#开发指南)
6. [API文档](#api文档)
7. [常见问题](#常见问题)

## 项目概述

本项目是一个模块化的游戏平台，支持多种游戏的集成与管理。平台提供了统一的用户界面和游戏运行环境，使开发者能够专注于游戏逻辑的实现，而不必处理底层框架的细节。

### 主要特点
- **模块化设计**：游戏与平台分离，便于独立开发和维护
- **自动发现机制**：平台自动发现并加载games目录下的游戏
- **统一接口**：提供标准的游戏接口，确保一致的用户体验
- **资源严格分离**：游戏和平台的资源文件严格分离，互不干扰
- **数据持久化**：使用SQLite存储平台设置和游戏数据
- **美观界面**：现代化UI设计，支持窗口缩放和最大化
- **绿色软件**：支持打包为Windows桌面应用，不侵入系统
- **可扩展性**：易于添加新游戏和功能

## 系统架构

### 整体结构
```
游戏平台
├── 平台核心 (platform/)
│   ├── 核心模块 (core/)
│   │   ├── 游戏管理器 (game_manager.py)
│   │   ├── 基础游戏类 (base_game.py)
│   │   ├── 游戏接口 (game_interface.py)
│   │   ├── 配置管理 (config.py)
│   │   └── 数据库管理 (database.py)
│   ├── 用户界面 (ui/)
│   │   ├── 主菜单 (main_menu.py)
│   │   └── UI组件 (button.py)
│   └── 资源目录 (assets/)
│       ├── 图片 (images/)
│       ├── 字体 (fonts/)
│       └── 音效 (sounds/)
├── 游戏目录 (games/)
│   └── 五子棋 (gomoku/)
│       ├── 游戏实现 (gomoku_game.py)
│       ├── 游戏入口 (main.py)
│       └── 资源目录 (assets/)
│           ├── 音乐 (music/)
│           ├── 音效 (sounds/)
│           └── 图片 (images/)
├── 数据目录 (data/)
│   └── 数据库文件 (platform.db)
├── 文档目录 (docs/)
└── 主程序 (main.py)
```

### 组件关系
```mermaid
graph TD
    A[主程序 main.py] --> B[游戏平台 GamePlatform]
    B --> C[游戏管理器 GameManager]
    B --> D[主菜单 MainMenu]
    C --> E[游戏发现与加载]
    D --> F[游戏列表展示]
    B --> G[游戏运行环境]
    G --> H[BaseGame基类]
    H --> I[具体游戏实现]
```

## 核心功能

### 1. 游戏管理
- **自动发现**：扫描games目录下的游戏文件夹
- **动态加载**：运行时加载游戏模块
- **信息管理**：存储和管理游戏元数据

### 2. 游戏接口
- **统一生命周期**：初始化、事件处理、更新、绘制
- **标准化事件**：键盘、鼠标等常见事件的处理
- **资源管理**：统一的资源加载和管理机制

### 3. 用户界面
- **主菜单**：展示可用游戏列表
- **游戏选择**：点击启动选中的游戏
- **返回机制**：游戏结束后返回主菜单

### 4. 数据管理
- **SQLite数据库**：存储平台设置和游戏数据
- **配置持久化**：窗口大小、音量等设置自动保存
- **游戏数据**：进度、分数、统计信息持久化存储

### 5. 游戏资源管理
- **音乐支持**：使用pygame.mixer.music加载背景音乐（MP3/OGG）
- **音效支持**：使用pygame.mixer.Sound加载音效（WAV）
- **图片支持**：使用pygame.image加载图片素材（PNG/JPG）
- **资源分离**：游戏资源与平台资源完全独立

### 6. UI与交互
- **现代化界面**：美观的用户界面设计
- **窗口管理**：支持最大化、可调整大小（最小1024×768）
- **响应式布局**：适应不同窗口尺寸

### 7. 开发与部署
- **绿色软件**：数据存储在应用目录，不侵入系统
- **打包支持**：使用PyInstaller打包为Windows可执行文件
- **错误处理**：友好的错误提示和异常处理
- **调试支持**：详细的日志输出

## 安装与运行

### 系统要求
- Python 3.8+
- pygame-ce 2.5.6（必需）
- SQLite 3.x（Python内置）
- Windows 10/11（推荐）

### 安装步骤

1. **克隆或下载项目**
   ```bash
   git clone <项目仓库地址>
   cd Game
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # 或
   source .venv/bin/activate  # Linux/Mac
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   # 或手动安装
   pip install pygame-ce==2.5.6
   ```

### 运行项目

**启动平台**
```bash
python main.py
```

**打包为Windows可执行文件**
```bash
pip install pyinstaller
pyinstaller --name="游戏平台" --windowed main.py
```

## 开发指南

### 添加新游戏

1. **创建游戏目录结构**
   ```
   games/
   └── your_game/
       ├── __init__.py
       ├── your_game_game.py  # 游戏实现
       ├── main.py  # 可选，游戏入口
       └── assets/  # 游戏资源（严格分离）
           ├── music/  # 背景音乐（MP3/OGG）
           ├── sounds/  # 音效（WAV）
           └── images/  # 图片素材（PNG/JPG）
   ```

2. **实现游戏类**
   ```python
   # your_game_game.py
   import pygame
   from platform.core.base_game import BaseGame
   import os
   
   # 游戏信息
   GAME_INFO = {
       "name": "你的游戏名称",
       "description": "游戏描述",
       "version": "1.0.0"
   }
   
   class YourGame(BaseGame):
       def init_game(self):
           # 初始化游戏
           # 加载游戏资源
           self.load_resources()
           
       def load_resources(self):
           # 获取游戏资源路径
           game_dir = os.path.dirname(__file__)
           assets_dir = os.path.join(game_dir, 'assets')
           
           # 加载音乐
           music_path = os.path.join(assets_dir, 'music', 'bgm.mp3')
           if os.path.exists(music_path):
               pygame.mixer.music.load(music_path)
               pygame.mixer.music.play(-1)  # 循环播放
           
           # 加载音效
           sound_path = os.path.join(assets_dir, 'sounds', 'click.wav')
           if os.path.exists(sound_path):
               self.click_sound = pygame.mixer.Sound(sound_path)
           
           # 加载图片
           image_path = os.path.join(assets_dir, 'images', 'sprite.png')
           if os.path.exists(image_path):
               self.sprite_image = pygame.image.load(image_path)
       
       def handle_event(self, event):
           # 处理事件
           if event.type == pygame.MOUSEBUTTONDOWN:
               if hasattr(self, 'click_sound'):
                   self.click_sound.play()
           return True
       
       def update(self):
           # 更新游戏状态
           pass
       
       def draw(self):
           # 绘制游戏
           self.screen.fill((255, 255, 255))
           if hasattr(self, 'sprite_image'):
               self.screen.blit(self.sprite_image, (100, 100))
   ```

3. **实现游戏接口（可选）**
   ```python
   from platform.core.game_interface import GameInterface
   
   class YourGame(BaseGame, GameInterface):
       def get_name(self):
           return "你的游戏名称"
       
       def get_description(self):
           return "游戏描述"
       
       # 实现其他接口方法...
   ```

### 游戏开发最佳实践

1. **遵循BaseGame接口**
   - 实现`init_game`、`handle_event`、`update`和`draw`方法
   - 使用`self.screen`进行绘制
   - 使用`self.width`和`self.height`获取屏幕尺寸

2. **资源管理**
   - **严格分离**：游戏资源必须放在游戏目录的assets子目录中，不能使用平台资源
   - **资源类型**：
     - 音乐文件：assets/music/（MP3或OGG格式）
     - 音效文件：assets/sounds/（WAV格式）
     - 图片素材：assets/images/（PNG或JPG格式）
   - **加载方式**：
     - 使用pygame.mixer.music加载和播放背景音乐
     - 使用pygame.mixer.Sound加载音效
     - 使用pygame.image.load加载图片
   - **资源来源**：
     - 资源文件需自行准备
     - 推荐免费资源网站：OpenGameArt.org、Freesound.org、Kenney.nl
     - 开发阶段可使用占位符（纯色图形、简单音效）
   - **错误处理**：考虑资源加载失败的情况，提供默认值或跳过

3. **事件处理**
   - ESC键应返回主菜单（由基类处理）
   - 其他按键和鼠标事件在`handle_event`中处理
   - 返回False表示游戏应结束

4. **性能考虑**
   - 避免在`draw`方法中进行重计算
   - 使用适当的帧率限制
   - 考虑使用对象池减少内存分配

## API文档

### BaseGame类

游戏基类，所有游戏应继承此类。

#### 方法

- `__init__(self, screen, *args, **kwargs)`
  - 初始化游戏
  - 参数：screen - pygame屏幕对象

- `init_game(self)`
  - 初始化游戏特定的设置（抽象方法）

- `handle_event(self, event)`
  - 处理游戏事件（抽象方法）
  - 返回：bool - 游戏是否继续运行

- `update(self)`
  - 更新游戏状态（抽象方法）

- `draw(self)`
  - 绘制游戏画面（抽象方法）

- `run(self)`
  - 运行游戏主循环

- `cleanup(self)`
  - 游戏结束后的清理工作

### GameInterface类

游戏接口，提供游戏元数据。

#### 方法

- `get_name(self) -> str`
  - 获取游戏名称

- `get_description(self) -> str`
  - 获取游戏描述

- `get_version(self) -> str`
  - 获取游戏版本

- `get_authors(self) -> list`
  - 获取游戏作者列表

- `get_min_players(self) -> int`
  - 获取最少玩家数量

- `get_max_players(self) -> int`
  - 获取最多玩家数量

- `get_thumbnail_path(self) -> str`
  - 获取游戏缩略图路径

- `get_dependencies(self) -> list`
  - 获取游戏依赖列表

### GameManager类

游戏管理器，负责游戏的发现、加载和管理。

#### 方法

- `discover_games(self)`
  - 自动发现并加载游戏

- `get_games(self) -> List[GameInfo]`
  - 获取所有游戏信息

- `get_game_list(self) -> List[str]`
  - 获取游戏ID列表

- `get_game_info(self, game_id: str) -> GameInfo`
  - 获取指定游戏的信息

- `load_game(self, game_info: GameInfo) -> Type`
  - 加载指定的游戏类

### Database类

数据库管理类，负责平台设置和游戏数据的持久化存储。

#### 方法

- `__init__(self, db_path: str)`
  - 初始化数据库连接

- `init_database(self)`
  - 初始化数据库表结构

- `get_setting(self, key: str, default=None)`
  - 获取平台设置

- `set_setting(self, key: str, value)`
  - 保存平台设置

- `get_game_data(self, game_id: str, key: str, default=None)`
  - 获取游戏数据

- `set_game_data(self, game_id: str, key: str, value)`
  - 保存游戏数据

- `get_all_game_data(self, game_id: str) -> dict`
  - 获取游戏的所有数据

- `close(self)`
  - 关闭数据库连接

### GameInfo类

游戏信息类，存储游戏元数据。

#### 属性

- `game_id: str` - 游戏ID
- `name: str` - 游戏名称
- `description: str` - 游戏描述
- `version: str` - 游戏版本
- `game_class: Type` - 游戏类
- `icon_path: str` - 图标路径

## 常见问题

### Q: 游戏资源文件从哪里获取？
A: 游戏资源（音乐、音效、图片）需要自行准备。pygame只提供加载和使用这些资源的功能，不包含资源本身。推荐以下免费资源网站：
- OpenGameArt.org：游戏美术资源
- Freesound.org：音效资源
- Kenney.nl：游戏素材包
- itch.io：各类游戏资源

开发阶段可以先使用简单的占位符（如纯色方块代替图片、基础音效等），后期再替换为正式资源。

### Q: 游戏无法被平台发现怎么办？
A: 请检查以下事项：
1. 游戏目录是否在games文件夹下
2. 游戏目录是否包含__init__.py文件
3. 游戏文件是否包含继承自BaseGame的类
4. 游戏类是否设置了is_game_class = True标记

### Q: 如何调试游戏？
A: 可以通过以下方式调试：
1. 使用print语句输出调试信息
2. 在游戏类中重写run方法添加自定义调试代码
3. 使用Python调试器（如pdb）设置断点

### Q: 游戏运行时出现错误怎么办？
A: 请检查：
1. 游戏是否正确实现了BaseGame的所有抽象方法
2. 资源路径是否正确
3. 是否有未处理的异常

### Q: 如何为游戏添加图标？
A: 在游戏目录下创建assets/images文件夹，并放置icon.png文件。平台会自动检测并显示游戏图标。

### Q: 如何使用数据库存储游戏数据？
A: 游戏可以通过BaseGame基类提供的数据库接口存储数据：
```python
# 保存游戏进度
self.db.set_game_data('your_game', 'level', 5)
self.db.set_game_data('your_game', 'score', 1000)

# 读取游戏进度
level = self.db.get_game_data('your_game', 'level', default=1)
score = self.db.get_game_data('your_game', 'score', default=0)
```

### Q: 如何打包为可执行文件？
A: 使用PyInstaller打包：
```bash
pip install pyinstaller
pyinstaller --name="游戏平台" --windowed --onefile main.py
```
生成的exe文件在dist目录下，可直接运行，无需安装Python环境。

### Q: 平台支持哪些操作系统？
A: 当前版本仅支持Windows 10/11。平台设计为绿色软件，所有数据存储在应用目录下，不会修改系统注册表或其他系统文件。

---

## 测试AI下棋（五子棋）

五子棋游戏集成了职业九段AI模式，支持豆包大模型驱动的智能对弈。

### 快速体验

1. **启动游戏**
   ```bash
   python main.py
   ```
   
2. **选择五子棋游戏**
   - 在主菜单点击"五子棋"卡片
   
3. **开始对弈**
   - 默认使用简单AI模式（无需配置）
   - 黑色棋子为玩家，白色棋子为AI
   - 点击棋盘落子

### 启用职业九段AI模式

如需体验更强的AI对手，可配置豆包大模型：

1. **点击"AI设置"按钮**
   
2. **填写配置信息**
   - API密钥：从[火山方舟控制台](https://console.volcengine.com/ark)获取
   - 推理接入点ID：创建推理接入点后复制ID
   
3. **选择"豆包"模式**
   
4. **保存并应用**

详细配置说明请查看：`games/gomoku/豆包AI配置说明.md`

### AI功能特色

- 🏆 **职业九段模式**：专业级棋力，掌握VCF/VCT高级战术
- 🧠 **实时思考记录**：右侧面板显示完整思考过程
- 📊 **战术分析**：10级战术优先级体系
- 🎨 **美观界面**：双栏布局，清晰直观
- 🖱️ **滚动查看**：鼠标滚轮查看完整AI记录
- ⚡ **智能降级**：API失败自动切换简单AI

### 界面说明

```
┌────────────┬─────────────┬──────────────────┐
│            │             │   🧠 AI思考记录   │
│            │  五子棋     │                  │
│   棋盘     │  ───────    │  - 职业九段模式  │
│   区域     │  当前回合   │  - 豆包AI驱动    │
│            │  AI模式     │  - 正在分析...   │
│            │  最近落子   │  - 目标位置: H8  │
│            │  战绩统计   │  - ✓ 落子完成    │
│            │  ───────    │                  │
│            │ 🔄重新开始  │  （支持滚动查看）│
│            │ ⚙️ AI设置   │                  │
└────────────┴─────────────┴──────────────────┘
```

### 更多文档

- 完整文档索引：`games/gomoku/文档索引.md`
- 专业模式说明：`games/gomoku/专业棋手模式说明.md`
- 配置指南：`games/gomoku/豆包AI配置说明.md`

---

## 更新日志

### v1.2.0（当前版本）
- ✅ 双栏界面布局（游戏信息 | AI思考记录）
- ✅ AI思考记录完整显示（支持滚动）
- ✅ 职业九段棋手模式
- ✅ 豆包AI集成（VCF/VCT战术）
- ✅ 实时思考过程可视化
- ✅ 多层安全检查（防止AI占位）
- ✅ 卡片式UI设计
- ✅ 颜色编码日志

### v1.1.0
- 职业九段AI模式
- AI提示词优化
- 战术体系完善

### v1.0.0（基础版本）
- 基础游戏平台框架
- 游戏自动发现与加载机制
- SQLite数据库支持
- 现代化UI设计（最小1024×768）
- 游戏资源管理系统
- Windows桌面端打包支持
- 五子棋示例游戏

---

## 贡献指南

欢迎为项目贡献代码！请遵循以下步骤：

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

请确保：
- 代码符合项目风格
- 添加适当的测试
- 更新相关文档

---

## 许可证

本项目采用MIT许可证，详情请参阅LICENSE文件。