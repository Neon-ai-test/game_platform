"""
游戏基类模块

定义所有游戏需要继承的基类，提供统一的游戏生命周期和接口。
"""

from abc import ABC, abstractmethod
import pygame
from typing import Optional
from .database import Database


class BaseGame(ABC):
    """
    游戏基类
    
    所有游戏都应该继承此类，并实现抽象方法。
    提供统一的游戏生命周期管理和资源访问接口。
    """
    
    # 类标记，用于游戏管理器识别游戏类
    is_game_class = True
    
    def __init__(self, screen: pygame.Surface, db: Database, *args, **kwargs):
        """
        初始化游戏
        
        Args:
            screen: pygame屏幕对象
            db: 数据库实例
            *args, **kwargs: 其他参数
        """
        self.screen = screen
        self.db = db
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.clock = pygame.time.Clock()
        self.running = False
        
        # 调用子类的初始化方法
        self.init_game()
    
    @abstractmethod
    def init_game(self):
        """
        初始化游戏特定的设置（抽象方法，子类必须实现）
        
        在此方法中进行游戏资源加载、变量初始化等操作。
        """
        pass
    
    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理游戏事件（抽象方法，子类必须实现）
        
        Args:
            event: pygame事件对象
            
        Returns:
            bool: 返回True继续游戏，返回False退出游戏
        """
        pass
    
    @abstractmethod
    def update(self):
        """
        更新游戏状态（抽象方法，子类必须实现）
        
        在此方法中更新游戏逻辑，如移动、碰撞检测等。
        每帧调用一次。
        """
        pass
    
    @abstractmethod
    def draw(self):
        """
        绘制游戏画面（抽象方法，子类必须实现）
        
        在此方法中绘制游戏画面。
        每帧调用一次，在update之后。
        """
        pass
    
    def run(self, fps: int = 60):
        """
        运行游戏主循环
        
        Args:
            fps: 目标帧率，默认60FPS
        """
        self.running = True
        
        while self.running:
            # 处理事件
            for event in pygame.event.get():
                # 统一处理退出事件
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                
                # 统一处理ESC键退出
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                    break
                
                # 调用子类事件处理
                if not self.handle_event(event):
                    self.running = False
                    break
            
            if not self.running:
                break
            
            # 更新游戏状态
            self.update()
            
            # 绘制游戏画面
            self.draw()
            
            # 更新显示
            pygame.display.flip()
            
            # 控制帧率
            self.clock.tick(fps)
        
        # 游戏结束清理
        self.cleanup()
    
    def cleanup(self):
        """
        游戏结束后的清理工作（可选重写）
        
        在游戏结束时自动调用，用于清理资源、保存数据等。
        子类可以重写此方法进行自定义清理。
        """
        pass
    
    def stop(self):
        """停止游戏循环"""
        self.running = False
    
    def get_fps(self) -> float:
        """
        获取当前实际帧率
        
        Returns:
            当前FPS值
        """
        return self.clock.get_fps()
    
    def get_screen_size(self) -> tuple:
        """
        获取屏幕尺寸
        
        Returns:
            (width, height) 元组
        """
        return (self.width, self.height)
    
    def get_screen_center(self) -> tuple:
        """
        获取屏幕中心坐标
        
        Returns:
            (center_x, center_y) 元组
        """
        return (self.width // 2, self.height // 2)
    
    def save_data(self, game_id: str, key: str, value):
        """
        保存游戏数据（便捷方法）
        
        Args:
            game_id: 游戏ID
            key: 数据键
            value: 数据值
        """
        self.db.set_game_data(game_id, key, value)
    
    def load_data(self, game_id: str, key: str, default=None):
        """
        加载游戏数据（便捷方法）
        
        Args:
            game_id: 游戏ID
            key: 数据键
            default: 默认值
            
        Returns:
            数据值或默认值
        """
        return self.db.get_game_data(game_id, key, default)
    
    def draw_text(self, text: str, pos: tuple, font_size: int = 32,
                  color: tuple = (255, 255, 255), 
                  center: bool = False):
        """
        绘制文本（便捷方法）
        
        Args:
            text: 要绘制的文本
            pos: 位置 (x, y)
            font_size: 字体大小
            color: 文本颜色 (R, G, B)
            center: 是否居中显示
        """
        font = pygame.font.Font(None, font_size)
        text_surface = font.render(text, True, color)
        
        if center:
            text_rect = text_surface.get_rect(center=pos)
            self.screen.blit(text_surface, text_rect)
        else:
            self.screen.blit(text_surface, pos)
    
    def draw_rect(self, rect: pygame.Rect, color: tuple, 
                   width: int = 0, border_radius: int = 0):
        """
        绘制矩形（便捷方法）
        
        Args:
            rect: 矩形对象
            color: 颜色 (R, G, B)
            width: 边框宽度，0表示填充
            border_radius: 圆角半径
        """
        pygame.draw.rect(self.screen, color, rect, width, border_radius)
    
    def fill_screen(self, color: tuple = (0, 0, 0)):
        """
        填充屏幕背景（便捷方法）
        
        Args:
            color: 背景颜色 (R, G, B)
        """
        self.screen.fill(color)


# 示例游戏实现
class ExampleGame(BaseGame):
    """示例游戏，用于测试BaseGame基类"""
    
    def init_game(self):
        """初始化示例游戏"""
        self.counter = 0
        self.message = "示例游戏 - 按空格增加计数器"
        
        # 从数据库加载上次的计数值
        self.counter = self.load_data('example_game', 'counter', 0)
        print(f"加载计数器: {self.counter}")
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """处理事件"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.counter += 1
                print(f"计数器: {self.counter}")
        
        return True  # 继续游戏
    
    def update(self):
        """更新游戏状态"""
        # 示例游戏没有需要更新的状态
        pass
    
    def draw(self):
        """绘制游戏画面"""
        # 填充背景
        self.fill_screen((50, 50, 50))
        
        # 绘制标题
        self.draw_text(
            self.message,
            self.get_screen_center(),
            font_size=36,
            color=(255, 255, 255),
            center=True
        )
        
        # 绘制计数器
        counter_pos = (self.width // 2, self.height // 2 + 50)
        self.draw_text(
            f"计数: {self.counter}",
            counter_pos,
            font_size=48,
            color=(0, 255, 0),
            center=True
        )
        
        # 绘制提示
        hint = "按ESC退出"
        hint_pos = (self.width // 2, self.height - 50)
        self.draw_text(
            hint,
            hint_pos,
            font_size=24,
            color=(150, 150, 150),
            center=True
        )
        
        # 绘制FPS
        fps_text = f"FPS: {self.get_fps():.1f}"
        self.draw_text(fps_text, (10, 10), font_size=24, color=(255, 255, 0))
    
    def cleanup(self):
        """清理资源"""
        # 保存计数器值
        self.save_data('example_game', 'counter', self.counter)
        print(f"保存计数器: {self.counter}")
        
        super().cleanup()


# 使用示例
if __name__ == "__main__":
    # 初始化pygame
    pygame.init()
    
    # 创建窗口
    screen = pygame.display.set_mode((1024, 768))
    pygame.display.set_caption("BaseGame 测试")
    
    # 创建数据库
    from .database import Database
    db = Database()
    db.init_database()
    
    # 创建并运行示例游戏
    game = ExampleGame(screen, db)
    game.run(fps=60)
    
    # 清理
    db.close()
    pygame.quit()
    
    print("\nBaseGame测试完成！")

