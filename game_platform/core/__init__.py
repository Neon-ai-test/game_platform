"""
游戏平台核心功能模块
"""

from .base_game import BaseGame
from .game_interface import GameInterface
from .game_manager import GameManager
from .config import Config
from .database import Database

__all__ = [
    'BaseGame',
    'GameInterface',
    'GameManager',
    'Config',
    'Database'
]

