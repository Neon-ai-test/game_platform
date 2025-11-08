"""
按钮UI组件模块

提供可点击的按钮UI组件，支持悬停效果和点击事件。
"""

import pygame
from typing import Optional, Callable, Tuple


class Button:
    """
    按钮UI组件
    
    提供美观的按钮界面，支持悬停和点击效果。
    """
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 text: str = "",
                 font_size: int = 32,
                 bg_color: Tuple[int, int, int] = (70, 130, 180),
                 text_color: Tuple[int, int, int] = (255, 255, 255),
                 hover_color: Tuple[int, int, int] = (100, 149, 237),
                 border_radius: int = 10,
                 on_click: Optional[Callable] = None):
        """
        初始化按钮
        
        Args:
            x: 按钮X坐标
            y: 按钮Y坐标
            width: 按钮宽度
            height: 按钮高度
            text: 按钮文本
            font_size: 字体大小
            bg_color: 背景颜色 (R, G, B)
            text_color: 文本颜色 (R, G, B)
            hover_color: 悬停时的颜色 (R, G, B)
            border_radius: 圆角半径
            on_click: 点击回调函数
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font_size = font_size
        self.bg_color = bg_color
        self.text_color = text_color
        self.hover_color = hover_color
        self.border_radius = border_radius
        self.on_click = on_click
        
        self.is_hovered = False
        self.is_pressed = False
        
        # 创建字体
        self.font = pygame.font.Font(None, font_size)
        
        # 渲染文本
        self._render_text()
    
    def _render_text(self):
        """渲染按钮文本"""
        self.text_surface = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)
    
    def set_text(self, text: str):
        """
        设置按钮文本
        
        Args:
            text: 新文本
        """
        self.text = text
        self._render_text()
    
    def set_position(self, x: int, y: int):
        """
        设置按钮位置
        
        Args:
            x: X坐标
            y: Y坐标
        """
        self.rect.x = x
        self.rect.y = y
        self._render_text()
    
    def set_size(self, width: int, height: int):
        """
        设置按钮尺寸
        
        Args:
            width: 宽度
            height: 高度
        """
        self.rect.width = width
        self.rect.height = height
        self._render_text()
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理事件
        
        Args:
            event: pygame事件对象
            
        Returns:
            如果按钮被点击返回True
        """
        if event.type == pygame.MOUSEMOTION:
            # 检查鼠标悬停
            self.is_hovered = self.rect.collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # 左键
                if self.rect.collidepoint(event.pos):
                    self.is_pressed = True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # 左键
                if self.is_pressed and self.rect.collidepoint(event.pos):
                    self.is_pressed = False
                    # 触发点击回调
                    if self.on_click:
                        self.on_click()
                    return True
                self.is_pressed = False
        
        return False
    
    def draw(self, screen: pygame.Surface):
        """
        绘制按钮
        
        Args:
            screen: pygame屏幕对象
        """
        # 选择颜色
        color = self.hover_color if self.is_hovered else self.bg_color
        
        # 如果按下，略微偏移
        rect = self.rect.copy()
        if self.is_pressed:
            rect.y += 2
        
        # 绘制按钮背景
        pygame.draw.rect(screen, color, rect, border_radius=self.border_radius)
        
        # 绘制边框
        border_color = (255, 255, 255, 100)
        pygame.draw.rect(screen, border_color, rect, width=2, border_radius=self.border_radius)
        
        # 绘制文本
        text_rect = self.text_rect.copy()
        if self.is_pressed:
            text_rect.y += 2
        screen.blit(self.text_surface, text_rect)
    
    def is_clicked(self, mouse_pos: Tuple[int, int]) -> bool:
        """
        检查鼠标位置是否在按钮内
        
        Args:
            mouse_pos: 鼠标位置 (x, y)
            
        Returns:
            如果在按钮内返回True
        """
        return self.rect.collidepoint(mouse_pos)
    
    def enable(self):
        """启用按钮"""
        self.enabled = True
    
    def disable(self):
        """禁用按钮"""
        self.enabled = False


class TextButton(Button):
    """纯文本按钮（无背景）"""
    
    def __init__(self, x: int, y: int, text: str = "",
                 font_size: int = 32,
                 text_color: Tuple[int, int, int] = (255, 255, 255),
                 hover_color: Tuple[int, int, int] = (255, 255, 0),
                 on_click: Optional[Callable] = None):
        """
        初始化文本按钮
        
        Args:
            x: 按钮X坐标
            y: 按钮Y坐标
            text: 按钮文本
            font_size: 字体大小
            text_color: 文本颜色
            hover_color: 悬停时的文本颜色
            on_click: 点击回调函数
        """
        self.x = x
        self.y = y
        self.text = text
        self.font_size = font_size
        self.normal_color = text_color
        self.hover_color = hover_color
        self.on_click = on_click
        
        self.is_hovered = False
        self.is_pressed = False
        
        # 创建字体并渲染文本
        self.font = pygame.font.Font(None, font_size)
        self._render_text()
    
    def _render_text(self):
        """渲染文本"""
        color = self.hover_color if self.is_hovered else self.normal_color
        self.text_surface = self.font.render(self.text, True, color)
        self.rect = self.text_surface.get_rect(x=self.x, y=self.y)
    
    def draw(self, screen: pygame.Surface):
        """绘制文本按钮"""
        self._render_text()
        
        rect = self.rect.copy()
        if self.is_pressed:
            rect.y += 2
        
        screen.blit(self.text_surface, rect)


# 使用示例
if __name__ == "__main__":
    # 初始化pygame
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("按钮组件测试")
    clock = pygame.time.Clock()
    
    # 创建按钮
    def on_button1_click():
        print("按钮1被点击！")
    
    def on_button2_click():
        print("按钮2被点击！")
    
    button1 = Button(
        300, 200, 200, 60,
        text="开始游戏",
        font_size=36,
        on_click=on_button1_click
    )
    
    button2 = Button(
        300, 280, 200, 60,
        text="退出",
        font_size=36,
        bg_color=(200, 50, 50),
        hover_color=(255, 80, 80),
        on_click=on_button2_click
    )
    
    text_button = TextButton(
        350, 360,
        text="设置",
        font_size=28,
        on_click=lambda: print("设置被点击！")
    )
    
    # 主循环
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            
            # 处理按钮事件
            button1.handle_event(event)
            button2.handle_event(event)
            text_button.handle_event(event)
        
        # 绘制
        screen.fill((30, 30, 30))
        
        # 绘制标题
        font = pygame.font.Font(None, 48)
        title = font.render("按钮组件测试", True, (255, 255, 255))
        title_rect = title.get_rect(center=(400, 100))
        screen.blit(title, title_rect)
        
        # 绘制按钮
        button1.draw(screen)
        button2.draw(screen)
        text_button.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    print("\n按钮测试完成！")

