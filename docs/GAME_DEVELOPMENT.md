# 游戏开发指南

## 概述

本文档详细说明如何为游戏平台开发新游戏。

## 快速开始

### 1. 创建游戏目录

在 `games/` 目录下创建您的游戏文件夹：

```
games/
└── your_game/
    ├── __init__.py
    ├── your_game_game.py
    └── assets/
        ├── music/
        ├── sounds/
        └── images/
```

### 2. 实现游戏类

创建 `your_game_game.py` 文件，继承 `BaseGame` 类：

```python
import pygame
import os
from platform.core.base_game import BaseGame

# 游戏信息（必需）
GAME_INFO = {
    "name": "你的游戏名称",
    "description": "游戏描述",
    "version": "1.0.0",
    "author": "作者名称"
}

class YourGame(BaseGame):
    """游戏主类"""
    
    def init_game(self):
        """初始化游戏（必需实现）"""
        self.load_resources()
        self.init_game_state()
    
    def load_resources(self):
        """加载游戏资源"""
        game_dir = os.path.dirname(__file__)
        assets_dir = os.path.join(game_dir, 'assets')
        
        # 加载音乐
        music_path = os.path.join(assets_dir, 'music', 'bgm.mp3')
        if os.path.exists(music_path):
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)  # 循环播放
        
        # 加载音效
        sound_path = os.path.join(assets_dir, 'sounds', 'click.wav')
        if os.path.exists(sound_path):
            self.click_sound = pygame.mixer.Sound(sound_path)
            self.click_sound.set_volume(0.7)
        
        # 加载图片
        image_path = os.path.join(assets_dir, 'images', 'sprite.png')
        if os.path.exists(image_path):
            self.sprite = pygame.image.load(image_path).convert_alpha()
    
    def init_game_state(self):
        """初始化游戏状态"""
        # 从数据库加载游戏进度
        self.level = self.db.get_game_data('your_game', 'level', default=1)
        self.score = self.db.get_game_data('your_game', 'score', default=0)
    
    def handle_event(self, event):
        """处理游戏事件（必需实现）"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                # 空格键逻辑
                if hasattr(self, 'click_sound'):
                    self.click_sound.play()
                return True
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # 鼠标点击逻辑
            mouse_pos = pygame.mouse.get_pos()
            # 处理点击...
            
        return True  # 返回True继续游戏，False退出游戏
    
    def update(self):
        """更新游戏状态（必需实现）"""
        # 更新游戏逻辑
        pass
    
    def draw(self):
        """绘制游戏画面（必需实现）"""
        # 清空屏幕
        self.screen.fill((255, 255, 255))
        
        # 绘制游戏元素
        if hasattr(self, 'sprite'):
            self.screen.blit(self.sprite, (100, 100))
        
        # 绘制文本
        font = pygame.font.Font(None, 36)
        text = font.render(f'Score: {self.score}', True, (0, 0, 0))
        self.screen.blit(text, (10, 10))
    
    def cleanup(self):
        """游戏结束清理（可选）"""
        # 保存游戏进度
        self.db.set_game_data('your_game', 'level', self.level)
        self.db.set_game_data('your_game', 'score', self.score)
        
        # 停止音乐
        pygame.mixer.music.stop()
        
        # 调用父类清理
        super().cleanup()
```

## 游戏资源管理

### 资源目录结构

```
your_game/
└── assets/
    ├── music/          # 背景音乐
    │   └── bgm.mp3     # MP3或OGG格式
    ├── sounds/         # 音效
    │   ├── click.wav   # WAV格式
    │   └── hit.wav
    └── images/         # 图片素材
        ├── sprite.png  # PNG格式（支持透明）
        └── icon.png    # 游戏图标（推荐64x64）
```

### 资源加载最佳实践

1. **使用相对路径**
```python
game_dir = os.path.dirname(__file__)
assets_dir = os.path.join(game_dir, 'assets')
```

2. **检查文件存在性**
```python
if os.path.exists(music_path):
    pygame.mixer.music.load(music_path)
```

3. **资源格式建议**
   - 音乐：MP3（文件小）或OGG（质量好）
   - 音效：WAV（无损）
   - 图片：PNG（支持透明）

4. **资源获取渠道**
   - [OpenGameArt.org](https://opengameart.org/) - 免费游戏素材
   - [Freesound.org](https://freesound.org/) - 免费音效库
   - [Kenney.nl](https://kenney.nl/) - 免费游戏资源包

## 数据持久化

### 使用数据库存储游戏数据

游戏可以通过 `self.db` 访问数据库接口：

```python
# 保存数据
self.db.set_game_data('your_game', 'level', 5)
self.db.set_game_data('your_game', 'score', 1000)
self.db.set_game_data('your_game', 'settings', {'difficulty': 'hard'})

# 读取数据
level = self.db.get_game_data('your_game', 'level', default=1)
score = self.db.get_game_data('your_game', 'score', default=0)
settings = self.db.get_game_data('your_game', 'settings', default={})

# 获取所有数据
all_data = self.db.get_all_game_data('your_game')
```

### 数据类型支持

数据库支持存储以下类型（会自动JSON序列化）：
- 数字：int, float
- 字符串：str
- 布尔值：bool
- 列表：list
- 字典：dict

## 游戏生命周期

```mermaid
graph TD
    A[游戏启动] --> B[__init__]
    B --> C[init_game]
    C --> D[游戏主循环]
    D --> E[handle_event]
    E --> F[update]
    F --> G[draw]
    G --> H{继续?}
    H -->|是| D
    H -->|否| I[cleanup]
    I --> J[返回主菜单]
```

## 常见问题

### Q: 如何退出游戏？
A: 在 `handle_event` 中返回 `False` 即可退出游戏并返回主菜单。ESC键由基类自动处理。

### Q: 如何获取屏幕尺寸？
A: 使用 `self.width` 和 `self.height` 属性。

### Q: 如何限制帧率？
A: 平台自动控制帧率为60FPS，无需游戏自行处理。

### Q: 游戏可以使用多线程吗？
A: 可以，但要注意pygame的绘制操作必须在主线程中进行。

## 调试技巧

### 1. 使用日志输出
```python
print(f"Debug: score = {self.score}")
```

### 2. 绘制调试信息
```python
def draw(self):
    # 正常绘制
    # ...
    
    # 调试信息
    font = pygame.font.Font(None, 24)
    debug_text = f"FPS: {self.clock.get_fps():.1f}"
    text_surface = font.render(debug_text, True, (255, 0, 0))
    self.screen.blit(text_surface, (10, self.height - 30))
```

### 3. 异常处理
```python
def update(self):
    try:
        # 游戏逻辑
        pass
    except Exception as e:
        print(f"Error in update: {e}")
        import traceback
        traceback.print_exc()
```

## 性能优化

1. **避免频繁的文件IO**：在 `init_game` 中一次性加载所有资源
2. **使用 convert()/convert_alpha()**：优化图片渲染性能
3. **减少重复绘制**：只在状态改变时更新画面
4. **使用精灵组**：pygame.sprite.Group 提供优化的批量绘制

## 示例游戏

参考 `games/gomoku/` 目录中的五子棋示例游戏，了解完整实现。

