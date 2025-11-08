"""
游戏接口模块

定义游戏应该实现的接口方法，用于提供游戏元数据信息。
"""

from abc import ABC, abstractmethod
from typing import List, Optional


class GameInterface(ABC):
    """
    游戏接口抽象类
    
    定义游戏需要提供的元数据接口。
    游戏类可以选择性实现此接口，也可以通过GAME_INFO字典提供信息。
    """
    
    @abstractmethod
    def get_name(self) -> str:
        """
        获取游戏名称
        
        Returns:
            游戏名称字符串
        """
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """
        获取游戏描述
        
        Returns:
            游戏描述字符串
        """
        pass
    
    def get_version(self) -> str:
        """
        获取游戏版本
        
        Returns:
            版本号字符串，默认 "1.0.0"
        """
        return "1.0.0"
    
    def get_authors(self) -> List[str]:
        """
        获取游戏作者列表
        
        Returns:
            作者名称列表
        """
        return ["Unknown"]
    
    def get_min_players(self) -> int:
        """
        获取最少玩家数量
        
        Returns:
            最少玩家数，默认 1
        """
        return 1
    
    def get_max_players(self) -> int:
        """
        获取最多玩家数量
        
        Returns:
            最多玩家数，默认 1
        """
        return 1
    
    def get_thumbnail_path(self) -> Optional[str]:
        """
        获取游戏缩略图路径
        
        Returns:
            缩略图文件路径，如果没有则返回 None
        """
        return None
    
    def get_icon_path(self) -> Optional[str]:
        """
        获取游戏图标路径
        
        Returns:
            图标文件路径，如果没有则返回 None
        """
        return None
    
    def get_dependencies(self) -> List[str]:
        """
        获取游戏依赖列表
        
        Returns:
            依赖包名称列表
        """
        return []
    
    def get_category(self) -> str:
        """
        获取游戏分类
        
        Returns:
            游戏分类，如 "益智"、"动作"、"策略" 等
        """
        return "其他"
    
    def get_difficulty(self) -> str:
        """
        获取游戏难度
        
        Returns:
            难度描述，如 "简单"、"中等"、"困难"
        """
        return "中等"
    
    def get_estimated_time(self) -> int:
        """
        获取预计游戏时长（分钟）
        
        Returns:
            预计时长，单位分钟，默认 30
        """
        return 30
    
    def supports_save(self) -> bool:
        """
        游戏是否支持存档
        
        Returns:
            如果支持存档返回 True
        """
        return True
    
    def supports_multiplayer(self) -> bool:
        """
        游戏是否支持多人游戏
        
        Returns:
            如果支持多人游戏返回 True
        """
        return self.get_max_players() > 1
    
    def get_controls_description(self) -> str:
        """
        获取操作说明
        
        Returns:
            操作说明文本
        """
        return "使用鼠标和键盘操作。按ESC键退出游戏。"
    
    def get_metadata(self) -> dict:
        """
        获取所有元数据
        
        Returns:
            包含所有元数据的字典
        """
        return {
            'name': self.get_name(),
            'description': self.get_description(),
            'version': self.get_version(),
            'authors': self.get_authors(),
            'min_players': self.get_min_players(),
            'max_players': self.get_max_players(),
            'thumbnail_path': self.get_thumbnail_path(),
            'icon_path': self.get_icon_path(),
            'dependencies': self.get_dependencies(),
            'category': self.get_category(),
            'difficulty': self.get_difficulty(),
            'estimated_time': self.get_estimated_time(),
            'supports_save': self.supports_save(),
            'supports_multiplayer': self.supports_multiplayer(),
            'controls_description': self.get_controls_description(),
        }


# 示例实现
class ExampleGameInterface(GameInterface):
    """示例游戏接口实现"""
    
    def get_name(self) -> str:
        return "示例游戏"
    
    def get_description(self) -> str:
        return "这是一个示例游戏，用于演示接口实现"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def get_authors(self) -> List[str]:
        return ["游戏开发者"]
    
    def get_category(self) -> str:
        return "益智"
    
    def get_controls_description(self) -> str:
        return "鼠标点击操作，ESC退出"


# 使用示例
if __name__ == "__main__":
    # 创建示例游戏实例
    game = ExampleGameInterface()
    
    # 获取各项元数据
    print("=== 游戏元数据 ===")
    print(f"游戏名称: {game.get_name()}")
    print(f"游戏描述: {game.get_description()}")
    print(f"版本: {game.get_version()}")
    print(f"作者: {', '.join(game.get_authors())}")
    print(f"分类: {game.get_category()}")
    print(f"难度: {game.get_difficulty()}")
    print(f"预计时长: {game.get_estimated_time()}分钟")
    print(f"支持存档: {game.supports_save()}")
    print(f"支持多人: {game.supports_multiplayer()}")
    print(f"操作说明: {game.get_controls_description()}")
    
    # 获取所有元数据
    print("\n=== 完整元数据 ===")
    metadata = game.get_metadata()
    for key, value in metadata.items():
        print(f"{key}: {value}")
    
    print("\n接口测试完成！")

