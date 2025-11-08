# 数据库设计文档

## 概述

游戏平台使用SQLite数据库存储平台设置和游戏数据。数据库文件默认位于 `data/platform.db`。

## 数据库表结构

### 1. platform_settings 表

存储平台全局设置。

```sql
CREATE TABLE IF NOT EXISTS platform_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 字段说明

- `key`: 设置项名称（主键）
- `value`: 设置项值（JSON格式字符串）
- `updated_at`: 最后更新时间

#### 常用设置项

| Key | Value 示例 | 说明 |
|-----|-----------|------|
| window_width | 1024 | 窗口宽度 |
| window_height | 768 | 窗口高度 |
| window_maximized | true/false | 窗口是否最大化 |
| master_volume | 0.8 | 主音量（0.0-1.0） |
| music_volume | 0.7 | 音乐音量 |
| sound_volume | 0.7 | 音效音量 |
| last_game | "gomoku" | 最后运行的游戏ID |

### 2. game_data 表

存储游戏相关数据（进度、分数等）。

```sql
CREATE TABLE IF NOT EXISTS game_data (
    game_id TEXT NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (game_id, key)
);
```

#### 字段说明

- `game_id`: 游戏唯一标识符
- `key`: 数据项名称
- `value`: 数据项值（JSON格式字符串）
- `updated_at`: 最后更新时间
- 联合主键: (game_id, key)

#### 示例数据

| game_id | key | value | updated_at |
|---------|-----|-------|------------|
| gomoku | level | 5 | 2024-01-01 12:00:00 |
| gomoku | score | 1000 | 2024-01-01 12:00:00 |
| gomoku | wins | 10 | 2024-01-01 12:00:00 |
| gomoku | losses | 3 | 2024-01-01 12:00:00 |

## API使用示例

### 平台设置

```python
from platform.core.database import Database

# 初始化数据库
db = Database('data/platform.db')
db.init_database()

# 保存设置
db.set_setting('window_width', 1280)
db.set_setting('window_height', 720)

# 读取设置
width = db.get_setting('window_width', default=1024)
height = db.get_setting('window_height', default=768)

# 关闭连接
db.close()
```

### 游戏数据

```python
# 保存游戏数据
db.set_game_data('gomoku', 'level', 5)
db.set_game_data('gomoku', 'score', 1000)

# 读取游戏数据
level = db.get_game_data('gomoku', 'level', default=1)
score = db.get_game_data('gomoku', 'score', default=0)

# 获取游戏的所有数据
all_data = db.get_all_game_data('gomoku')
# 返回: {'level': 5, 'score': 1000, 'wins': 10, 'losses': 3}
```

## 数据备份与恢复

### 备份

```python
import shutil
shutil.copy('data/platform.db', 'data/platform_backup.db')
```

### 恢复

```python
import shutil
shutil.copy('data/platform_backup.db', 'data/platform.db')
```

## 注意事项

1. **数据类型**: 所有值都以文本形式存储，使用时需要进行类型转换
2. **JSON序列化**: 复杂数据结构使用JSON格式存储
3. **线程安全**: SQLite支持多线程读取，但写入操作需要串行化
4. **绿色软件**: 数据库文件存储在应用目录，不侵入系统
5. **错误处理**: 数据库操作应包含异常处理，确保程序稳定性

## 未来扩展

可能的扩展功能：
- 游戏统计数据表
- 用户成就系统
- 游戏设置表（每个游戏独立设置）
- 数据版本迁移机制

