"""
数据库管理模块

提供SQLite数据库的连接、初始化和数据操作功能。
用于存储平台设置和游戏数据。
"""

import sqlite3
import json
import os
from typing import Any, Optional, Dict
from datetime import datetime


class Database:
    """数据库管理类"""
    
    def __init__(self, db_path: str = "data/platform.db"):
        """
        初始化数据库连接
        
        Args:
            db_path: 数据库文件路径，默认为 data/platform.db
        """
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        
        # 确保数据目录存在
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        # 连接数据库
        self._connect()
    
    def _connect(self):
        """建立数据库连接"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            print(f"数据库连接成功: {self.db_path}")
        except sqlite3.Error as e:
            print(f"数据库连接失败: {e}")
            raise
    
    def init_database(self):
        """
        初始化数据库表结构
        
        创建 platform_settings 和 game_data 表
        """
        try:
            # 创建平台设置表
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS platform_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建游戏数据表
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS game_data (
                    game_id TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (game_id, key)
                )
            """)
            
            self.conn.commit()
            print("数据库表初始化成功")
            
        except sqlite3.Error as e:
            print(f"数据库初始化失败: {e}")
            raise
    
    def _serialize_value(self, value: Any) -> str:
        """
        将Python值序列化为JSON字符串
        
        Args:
            value: 要序列化的值
            
        Returns:
            JSON字符串
        """
        return json.dumps(value, ensure_ascii=False)
    
    def _deserialize_value(self, value: str) -> Any:
        """
        将JSON字符串反序列化为Python值
        
        Args:
            value: JSON字符串
            
        Returns:
            Python对象
        """
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            # 如果不是JSON格式，返回原始字符串
            return value
    
    # ==================== 平台设置操作 ====================
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """
        获取平台设置
        
        Args:
            key: 设置项名称
            default: 默认值（如果设置不存在）
            
        Returns:
            设置值，如果不存在则返回默认值
        """
        try:
            self.cursor.execute(
                "SELECT value FROM platform_settings WHERE key = ?",
                (key,)
            )
            result = self.cursor.fetchone()
            
            if result:
                return self._deserialize_value(result[0])
            return default
            
        except sqlite3.Error as e:
            print(f"读取设置失败 [{key}]: {e}")
            return default
    
    def set_setting(self, key: str, value: Any):
        """
        保存平台设置
        
        Args:
            key: 设置项名称
            value: 设置值（支持int, float, str, bool, list, dict）
        """
        try:
            serialized_value = self._serialize_value(value)
            
            self.cursor.execute("""
                INSERT OR REPLACE INTO platform_settings (key, value, updated_at)
                VALUES (?, ?, ?)
            """, (key, serialized_value, datetime.now().isoformat()))
            
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"保存设置失败 [{key}]: {e}")
            raise
    
    def delete_setting(self, key: str):
        """
        删除平台设置
        
        Args:
            key: 设置项名称
        """
        try:
            self.cursor.execute(
                "DELETE FROM platform_settings WHERE key = ?",
                (key,)
            )
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"删除设置失败 [{key}]: {e}")
            raise
    
    def get_all_settings(self) -> Dict[str, Any]:
        """
        获取所有平台设置
        
        Returns:
            包含所有设置的字典
        """
        try:
            self.cursor.execute("SELECT key, value FROM platform_settings")
            results = self.cursor.fetchall()
            
            settings = {}
            for key, value in results:
                settings[key] = self._deserialize_value(value)
            
            return settings
            
        except sqlite3.Error as e:
            print(f"读取所有设置失败: {e}")
            return {}
    
    # ==================== 游戏数据操作 ====================
    
    def get_game_data(self, game_id: str, key: str, default: Any = None) -> Any:
        """
        获取游戏数据
        
        Args:
            game_id: 游戏ID
            key: 数据项名称
            default: 默认值（如果数据不存在）
            
        Returns:
            数据值，如果不存在则返回默认值
        """
        try:
            self.cursor.execute(
                "SELECT value FROM game_data WHERE game_id = ? AND key = ?",
                (game_id, key)
            )
            result = self.cursor.fetchone()
            
            if result:
                return self._deserialize_value(result[0])
            return default
            
        except sqlite3.Error as e:
            print(f"读取游戏数据失败 [{game_id}.{key}]: {e}")
            return default
    
    def set_game_data(self, game_id: str, key: str, value: Any):
        """
        保存游戏数据
        
        Args:
            game_id: 游戏ID
            key: 数据项名称
            value: 数据值（支持int, float, str, bool, list, dict）
        """
        try:
            serialized_value = self._serialize_value(value)
            
            self.cursor.execute("""
                INSERT OR REPLACE INTO game_data (game_id, key, value, updated_at)
                VALUES (?, ?, ?, ?)
            """, (game_id, key, serialized_value, datetime.now().isoformat()))
            
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"保存游戏数据失败 [{game_id}.{key}]: {e}")
            raise
    
    def delete_game_data(self, game_id: str, key: str):
        """
        删除游戏数据
        
        Args:
            game_id: 游戏ID
            key: 数据项名称
        """
        try:
            self.cursor.execute(
                "DELETE FROM game_data WHERE game_id = ? AND key = ?",
                (game_id, key)
            )
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"删除游戏数据失败 [{game_id}.{key}]: {e}")
            raise
    
    def get_all_game_data(self, game_id: str) -> Dict[str, Any]:
        """
        获取游戏的所有数据
        
        Args:
            game_id: 游戏ID
            
        Returns:
            包含该游戏所有数据的字典
        """
        try:
            self.cursor.execute(
                "SELECT key, value FROM game_data WHERE game_id = ?",
                (game_id,)
            )
            results = self.cursor.fetchall()
            
            data = {}
            for key, value in results:
                data[key] = self._deserialize_value(value)
            
            return data
            
        except sqlite3.Error as e:
            print(f"读取游戏所有数据失败 [{game_id}]: {e}")
            return {}
    
    def delete_all_game_data(self, game_id: str):
        """
        删除游戏的所有数据
        
        Args:
            game_id: 游戏ID
        """
        try:
            self.cursor.execute(
                "DELETE FROM game_data WHERE game_id = ?",
                (game_id,)
            )
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"删除游戏所有数据失败 [{game_id}]: {e}")
            raise
    
    # ==================== 工具方法 ====================
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            try:
                self.conn.commit()
                self.conn.close()
                print("数据库连接已关闭")
            except Exception as e:
                pass  # 忽略关闭时的错误
            finally:
                self.conn = None  # 标记为已关闭
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()
    
    def __del__(self):
        """析构函数，确保连接关闭"""
        if self.conn:
            self.close()


# 使用示例
if __name__ == "__main__":
    # 创建数据库实例
    db = Database()
    db.init_database()
    
    # 测试平台设置
    print("\n=== 测试平台设置 ===")
    db.set_setting('window_width', 1024)
    db.set_setting('window_height', 768)
    db.set_setting('master_volume', 0.8)
    
    print(f"窗口宽度: {db.get_setting('window_width')}")
    print(f"窗口高度: {db.get_setting('window_height')}")
    print(f"主音量: {db.get_setting('master_volume')}")
    
    # 测试游戏数据
    print("\n=== 测试游戏数据 ===")
    db.set_game_data('gomoku', 'level', 5)
    db.set_game_data('gomoku', 'score', 1000)
    db.set_game_data('gomoku', 'settings', {'difficulty': 'hard', 'ai_enabled': True})
    
    print(f"关卡: {db.get_game_data('gomoku', 'level')}")
    print(f"分数: {db.get_game_data('gomoku', 'score')}")
    print(f"设置: {db.get_game_data('gomoku', 'settings')}")
    
    # 获取所有游戏数据
    print("\n=== 所有游戏数据 ===")
    all_data = db.get_all_game_data('gomoku')
    print(all_data)
    
    # 关闭数据库
    db.close()
    
    print("\n数据库测试完成！")

