"""
配置管理模块

提供平台配置的统一管理，包括窗口设置、音量控制等。
基于Database模块进行持久化存储。
"""

from typing import Any, Optional
from .database import Database


class Config:
    """平台配置管理类"""
    
    # 默认配置
    DEFAULT_SETTINGS = {
        'window_width': 1024,
        'window_height': 768,
        'window_maximized': False,
        'master_volume': 0.8,
        'music_volume': 0.7,
        'sound_volume': 0.7,
        'last_game': None,
        'fullscreen': False,
        'fps': 60,
    }
    
    def __init__(self, db: Database):
        """
        初始化配置管理器
        
        Args:
            db: Database实例
        """
        self.db = db
        self._cache = {}
        self._load_cache()
    
    def _load_cache(self):
        """从数据库加载配置到缓存"""
        all_settings = self.db.get_all_settings()
        self._cache = {**self.DEFAULT_SETTINGS, **all_settings}
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置项名称
            default: 默认值（如果配置不存在且无系统默认值）
            
        Returns:
            配置值
        """
        if key in self._cache:
            return self._cache[key]
        
        if key in self.DEFAULT_SETTINGS:
            return self.DEFAULT_SETTINGS[key]
        
        return default
    
    def set(self, key: str, value: Any):
        """
        设置配置值
        
        Args:
            key: 配置项名称
            value: 配置值
        """
        self._cache[key] = value
        self.db.set_setting(key, value)
    
    def reset(self, key: str):
        """
        重置配置项为默认值
        
        Args:
            key: 配置项名称
        """
        if key in self.DEFAULT_SETTINGS:
            self.set(key, self.DEFAULT_SETTINGS[key])
        else:
            if key in self._cache:
                del self._cache[key]
            self.db.delete_setting(key)
    
    def reset_all(self):
        """重置所有配置为默认值"""
        for key in self.DEFAULT_SETTINGS:
            self.set(key, self.DEFAULT_SETTINGS[key])
    
    # ==================== 窗口配置 ====================
    
    @property
    def window_width(self) -> int:
        """获取窗口宽度"""
        return self.get('window_width')
    
    @window_width.setter
    def window_width(self, value: int):
        """设置窗口宽度"""
        # 确保不小于最小尺寸
        value = max(1024, value)
        self.set('window_width', value)
    
    @property
    def window_height(self) -> int:
        """获取窗口高度"""
        return self.get('window_height')
    
    @window_height.setter
    def window_height(self, value: int):
        """设置窗口高度"""
        # 确保不小于最小尺寸
        value = max(768, value)
        self.set('window_height', value)
    
    @property
    def window_size(self) -> tuple:
        """获取窗口尺寸 (width, height)"""
        return (self.window_width, self.window_height)
    
    @window_size.setter
    def window_size(self, value: tuple):
        """设置窗口尺寸"""
        width, height = value
        self.window_width = width
        self.window_height = height
    
    @property
    def window_maximized(self) -> bool:
        """获取窗口是否最大化"""
        return self.get('window_maximized')
    
    @window_maximized.setter
    def window_maximized(self, value: bool):
        """设置窗口是否最大化"""
        self.set('window_maximized', value)
    
    @property
    def fullscreen(self) -> bool:
        """获取是否全屏"""
        return self.get('fullscreen')
    
    @fullscreen.setter
    def fullscreen(self, value: bool):
        """设置是否全屏"""
        self.set('fullscreen', value)
    
    # ==================== 音量配置 ====================
    
    @property
    def master_volume(self) -> float:
        """获取主音量 (0.0-1.0)"""
        return self.get('master_volume')
    
    @master_volume.setter
    def master_volume(self, value: float):
        """设置主音量"""
        value = max(0.0, min(1.0, value))
        self.set('master_volume', value)
    
    @property
    def music_volume(self) -> float:
        """获取音乐音量 (0.0-1.0)"""
        return self.get('music_volume')
    
    @music_volume.setter
    def music_volume(self, value: float):
        """设置音乐音量"""
        value = max(0.0, min(1.0, value))
        self.set('music_volume', value)
    
    @property
    def sound_volume(self) -> float:
        """获取音效音量 (0.0-1.0)"""
        return self.get('sound_volume')
    
    @sound_volume.setter
    def sound_volume(self, value: float):
        """设置音效音量"""
        value = max(0.0, min(1.0, value))
        self.set('sound_volume', value)
    
    def get_actual_music_volume(self) -> float:
        """获取实际音乐音量（主音量 × 音乐音量）"""
        return self.master_volume * self.music_volume
    
    def get_actual_sound_volume(self) -> float:
        """获取实际音效音量（主音量 × 音效音量）"""
        return self.master_volume * self.sound_volume
    
    # ==================== 游戏配置 ====================
    
    @property
    def last_game(self) -> Optional[str]:
        """获取最后运行的游戏ID"""
        return self.get('last_game')
    
    @last_game.setter
    def last_game(self, value: Optional[str]):
        """设置最后运行的游戏ID"""
        self.set('last_game', value)
    
    @property
    def fps(self) -> int:
        """获取目标帧率"""
        return self.get('fps')
    
    @fps.setter
    def fps(self, value: int):
        """设置目标帧率"""
        value = max(30, min(144, value))  # 限制在30-144之间
        self.set('fps', value)
    
    # ==================== 工具方法 ====================
    
    def get_all(self) -> dict:
        """获取所有配置"""
        return self._cache.copy()
    
    def __repr__(self) -> str:
        """字符串表示"""
        return f"Config({len(self._cache)} settings)"


# 使用示例
if __name__ == "__main__":
    # 创建数据库和配置管理器
    db = Database()
    db.init_database()
    
    config = Config(db)
    
    # 测试窗口配置
    print("\n=== 窗口配置 ===")
    print(f"窗口尺寸: {config.window_size}")
    print(f"是否最大化: {config.window_maximized}")
    
    # 修改配置
    config.window_width = 1280
    config.window_height = 720
    print(f"新窗口尺寸: {config.window_size}")
    
    # 测试音量配置
    print("\n=== 音量配置 ===")
    print(f"主音量: {config.master_volume}")
    print(f"音乐音量: {config.music_volume}")
    print(f"音效音量: {config.sound_volume}")
    print(f"实际音乐音量: {config.get_actual_music_volume()}")
    print(f"实际音效音量: {config.get_actual_sound_volume()}")
    
    # 修改音量
    config.master_volume = 0.6
    print(f"调整后主音量: {config.master_volume}")
    print(f"调整后实际音乐音量: {config.get_actual_music_volume()}")
    
    # 测试游戏配置
    print("\n=== 游戏配置 ===")
    config.last_game = "gomoku"
    print(f"最后游戏: {config.last_game}")
    print(f"目标帧率: {config.fps}")
    
    # 显示所有配置
    print("\n=== 所有配置 ===")
    all_config = config.get_all()
    for key, value in all_config.items():
        print(f"{key}: {value}")
    
    # 重置配置
    print("\n=== 重置配置 ===")
    config.reset('window_width')
    print(f"重置后窗口宽度: {config.window_width}")
    
    db.close()
    print("\n配置测试完成！")

