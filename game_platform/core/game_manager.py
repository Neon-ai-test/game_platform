"""
游戏管理器模块

负责自动发现、加载和管理games目录下的游戏。
"""

import os
import sys
import importlib
import inspect
from typing import List, Dict, Optional, Type
from dataclasses import dataclass
from .base_game import BaseGame


@dataclass
class GameInfo:
    """
    游戏信息类
    
    存储游戏的元数据信息
    """
    game_id: str  # 游戏唯一标识（目录名）
    name: str  # 游戏名称
    description: str  # 游戏描述
    version: str  # 版本号
    author: str  # 作者
    game_class: Type[BaseGame]  # 游戏类
    module_path: str  # 模块路径
    game_dir: str  # 游戏目录路径
    icon_path: Optional[str] = None  # 图标路径
    
    def __repr__(self) -> str:
        return f"GameInfo(id={self.game_id}, name={self.name}, version={self.version})"


class GameManager:
    """
    游戏管理器
    
    负责自动发现和加载games目录下的游戏
    """
    
    def __init__(self, games_dir: str = "games"):
        """
        初始化游戏管理器
        
        Args:
            games_dir: 游戏目录路径，默认为 "games"
        """
        self.games_dir = games_dir
        self.games: Dict[str, GameInfo] = {}
        
        # 确保games目录存在
        if not os.path.exists(games_dir):
            os.makedirs(games_dir)
            print(f"创建游戏目录: {games_dir}")
    
    def discover_games(self) -> int:
        """
        自动发现并加载游戏
        
        扫描games目录下的所有子目录，寻找游戏类并加载。
        
        Returns:
            发现的游戏数量
        """
        self.games.clear()
        discovered_count = 0
        
        # 确保games目录在Python路径中
        if self.games_dir not in sys.path:
            sys.path.insert(0, self.games_dir)
        
        # 扫描games目录
        if not os.path.exists(self.games_dir):
            print(f"警告: 游戏目录不存在: {self.games_dir}")
            return 0
        
        for game_folder in os.listdir(self.games_dir):
            game_path = os.path.join(self.games_dir, game_folder)
            
            # 跳过非目录和特殊目录
            if not os.path.isdir(game_path):
                continue
            if game_folder.startswith('_') or game_folder.startswith('.'):
                continue
            
            # 尝试加载游戏
            try:
                game_info = self._load_game_from_folder(game_folder, game_path)
                if game_info:
                    self.games[game_info.game_id] = game_info
                    discovered_count += 1
                    print(f"发现游戏: {game_info.name} (v{game_info.version})")
            except Exception as e:
                print(f"加载游戏失败 [{game_folder}]: {e}")
                import traceback
                traceback.print_exc()
        
        print(f"\n共发现 {discovered_count} 个游戏")
        return discovered_count
    
    def _load_game_from_folder(self, game_folder: str, game_path: str) -> Optional[GameInfo]:
        """
        从游戏文件夹加载游戏
        
        Args:
            game_folder: 游戏文件夹名称
            game_path: 游戏文件夹完整路径
            
        Returns:
            GameInfo对象，如果加载失败返回None
        """
        # 检查是否有__init__.py
        init_file = os.path.join(game_path, '__init__.py')
        if not os.path.exists(init_file):
            print(f"跳过: {game_folder} (缺少__init__.py)")
            return None
        
        # 查找游戏模块文件 (game_name_game.py)
        game_module_file = f"{game_folder}_game.py"
        game_module_path = os.path.join(game_path, game_module_file)
        
        if not os.path.exists(game_module_path):
            print(f"跳过: {game_folder} (缺少 {game_module_file})")
            return None
        
        # 导入游戏模块
        try:
            module_name = f"{game_folder}.{game_folder}_game"
            
            # 如果模块已加载，重新加载
            if module_name in sys.modules:
                module = importlib.reload(sys.modules[module_name])
            else:
                module = importlib.import_module(module_name)
            
            # 查找游戏类
            game_class = self._find_game_class(module)
            if not game_class:
                print(f"跳过: {game_folder} (未找到游戏类)")
                return None
            
            # 获取游戏信息
            game_info_dict = getattr(module, 'GAME_INFO', {})
            
            # 查找图标
            icon_path = self._find_icon(game_path)
            
            # 创建GameInfo对象
            game_info = GameInfo(
                game_id=game_folder,
                name=game_info_dict.get('name', game_folder),
                description=game_info_dict.get('description', '暂无描述'),
                version=game_info_dict.get('version', '1.0.0'),
                author=game_info_dict.get('author', 'Unknown'),
                game_class=game_class,
                module_path=module_name,
                game_dir=game_path,
                icon_path=icon_path
            )
            
            return game_info
            
        except Exception as e:
            raise Exception(f"导入游戏模块失败: {e}")
    
    def _find_game_class(self, module) -> Optional[Type[BaseGame]]:
        """
        在模块中查找游戏类
        
        Args:
            module: Python模块对象
            
        Returns:
            游戏类，如果未找到返回None
        """
        for name, obj in inspect.getmembers(module):
            # 检查是否是类
            if not inspect.isclass(obj):
                continue
            
            # 检查是否是BaseGame的子类
            if not issubclass(obj, BaseGame):
                continue
            
            # 排除BaseGame本身
            if obj is BaseGame:
                continue
            
            # 检查是否有游戏类标记
            if hasattr(obj, 'is_game_class') and obj.is_game_class:
                return obj
        
        return None
    
    def _find_icon(self, game_path: str) -> Optional[str]:
        """
        查找游戏图标
        
        Args:
            game_path: 游戏目录路径
            
        Returns:
            图标路径，如果未找到返回None
        """
        # 常见的图标位置
        icon_paths = [
            os.path.join(game_path, 'assets', 'images', 'icon.png'),
            os.path.join(game_path, 'assets', 'icon.png'),
            os.path.join(game_path, 'icon.png'),
        ]
        
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                return icon_path
        
        return None
    
    def get_games(self) -> List[GameInfo]:
        """
        获取所有游戏信息
        
        Returns:
            游戏信息列表
        """
        return list(self.games.values())
    
    def get_game_list(self) -> List[str]:
        """
        获取游戏ID列表
        
        Returns:
            游戏ID列表
        """
        return list(self.games.keys())
    
    def get_game_info(self, game_id: str) -> Optional[GameInfo]:
        """
        获取指定游戏的信息
        
        Args:
            game_id: 游戏ID
            
        Returns:
            游戏信息，如果不存在返回None
        """
        return self.games.get(game_id)
    
    def has_game(self, game_id: str) -> bool:
        """
        检查游戏是否存在
        
        Args:
            game_id: 游戏ID
            
        Returns:
            如果存在返回True
        """
        return game_id in self.games
    
    def load_game(self, game_id: str) -> Optional[Type[BaseGame]]:
        """
        加载指定的游戏类
        
        Args:
            game_id: 游戏ID
            
        Returns:
            游戏类，如果不存在返回None
        """
        game_info = self.get_game_info(game_id)
        if game_info:
            return game_info.game_class
        return None
    
    def get_game_count(self) -> int:
        """
        获取游戏数量
        
        Returns:
            游戏总数
        """
        return len(self.games)
    
    def print_games(self):
        """打印所有游戏信息（调试用）"""
        print("\n=== 已加载的游戏 ===")
        if not self.games:
            print("(无)")
            return
        
        for game_info in self.games.values():
            print(f"\nID: {game_info.game_id}")
            print(f"  名称: {game_info.name}")
            print(f"  描述: {game_info.description}")
            print(f"  版本: {game_info.version}")
            print(f"  作者: {game_info.author}")
            print(f"  模块: {game_info.module_path}")
            print(f"  图标: {game_info.icon_path or '(无)'}")


# 使用示例
if __name__ == "__main__":
    # 创建游戏管理器
    manager = GameManager()
    
    # 发现游戏
    count = manager.discover_games()
    
    # 打印游戏信息
    manager.print_games()
    
    # 获取游戏列表
    game_list = manager.get_game_list()
    print(f"\n游戏列表: {game_list}")
    
    # 测试加载游戏
    if game_list:
        first_game_id = game_list[0]
        game_class = manager.load_game(first_game_id)
        print(f"\n成功加载游戏类: {game_class}")
    
    print("\n游戏管理器测试完成！")

