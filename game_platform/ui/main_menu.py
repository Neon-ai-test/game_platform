"""
主菜单UI模块 - Steam风格界面

提供游戏平台的主菜单界面，展示游戏列表并支持游戏选择。
"""

import pygame
from typing import Optional, Callable
from game_platform.core.game_manager import GameManager, GameInfo
from game_platform.ui.button import Button


class MainMenu:
    """
    主菜单类 - Steam风格界面
    
    展示游戏列表，允许用户选择要玩的游戏。
    """
    
    def __init__(self, screen: pygame.Surface, game_manager: GameManager):
        """
        初始化主菜单
        
        Args:
            screen: pygame屏幕对象
            game_manager: 游戏管理器实例
        """
        self.screen = screen
        self.game_manager = game_manager
        self.width = screen.get_width()
        self.height = screen.get_height()
        
        self.selected_game: Optional[str] = None
        self.running = True
        
        # Steam风格配色
        self.colors = {
            'background': (27, 40, 56),        # 深蓝灰背景
            'header': (23, 33, 48),            # 顶栏背景
            'card_bg': (35, 50, 70),           # 卡片背景
            'card_hover': (42, 59, 82),        # 卡片悬停
            'text': (255, 255, 255),           # 主文字
            'text_dim': (141, 173, 206),       # 次要文字
            'accent': (102, 192, 244),         # 强调色（蓝色）
            'border': (0, 0, 0, 0),            # 边框（透明）
        }
        
        # 加载中文字体
        self._load_fonts()
        
        # 创建游戏卡片
        self._create_game_cards()
    
    def _load_fonts(self):
        """加载字体"""
        fonts_to_try = ['microsoftyahei', 'microsoft yahei', 'simhei', 'simsun']
        font_found = False
        
        for font_name in fonts_to_try:
            try:
                self.title_font = pygame.font.SysFont(font_name, 36, bold=True)
                self.subtitle_font = pygame.font.SysFont(font_name, 24)
                self.normal_font = pygame.font.SysFont(font_name, 20)
                font_found = True
                print(f"✓ 使用字体: {font_name}")
                break
            except:
                continue
        
        if not font_found:
            self.title_font = pygame.font.Font(None, 36)
            self.subtitle_font = pygame.font.Font(None, 24)
            self.normal_font = pygame.font.Font(None, 20)
            print("⚠ 使用默认字体")
    
    def _create_game_cards(self):
        """创建游戏卡片（Steam风格大卡片）"""
        self.game_cards = []
        games = self.game_manager.get_games()
        
        if not games:
            return
        
        # Steam风格布局 - 大卡片横向排列
        card_width = 460
        card_height = 215
        padding = 30
        start_x = 50
        start_y = 180
        cards_per_row = 2  # 每行2个卡片
        
        for i, game_info in enumerate(games):
            row = i // cards_per_row
            col = i % cards_per_row
            
            x = start_x + col * (card_width + padding)
            y = start_y + row * (card_height + padding)
            
            card = SteamGameCard(
                x, y, card_width, card_height,
                game_info=game_info,
                on_click=lambda gid=game_info.game_id: self._on_game_selected(gid)
            )
            
            self.game_cards.append(card)
    
    def _on_game_selected(self, game_id: str):
        """游戏被选中的回调"""
        print(f"启动游戏: {game_id}")
        self.selected_game = game_id
        self.running = False
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        for card in self.game_cards:
            card.handle_event(event)
    
    def draw(self):
        """绘制主菜单"""
        # 背景
        self.screen.fill(self.colors['background'])
        
        # 顶部标题栏
        self._draw_header()
        
        # 游戏库区域
        if self.game_cards:
            self._draw_library_label()
            for card in self.game_cards:
                card.draw(self.screen)
        else:
            self._draw_empty_state()
        
        # 底部提示
        self._draw_footer()
    
    def _draw_header(self):
        """绘制顶部标题栏（Steam风格）"""
        header_height = 80
        pygame.draw.rect(self.screen, self.colors['header'], (0, 0, self.width, header_height))
        
        # 标题
        title = self.title_font.render("游戏平台", True, self.colors['text'])
        self.screen.blit(title, (50, 25))
    
    def _draw_library_label(self):
        """绘制游戏库标签"""
        label_text = "游戏库"
        label = self.subtitle_font.render(label_text, True, self.colors['text'])
        self.screen.blit(label, (50, 120))
        
        # 游戏数量
        game_count = len(self.game_cards)
        count_text = f"{game_count} 款游戏"
        count = self.normal_font.render(count_text, True, self.colors['text_dim'])
        self.screen.blit(count, (180, 125))
    
    def _draw_footer(self):
        """绘制底部提示"""
        hint_text = "ESC - 退出"
        hint = self.normal_font.render(hint_text, True, self.colors['text_dim'])
        self.screen.blit(hint, (50, self.height - 40))
    
    def _draw_empty_state(self):
        """绘制空状态"""
        # 空状态容器
        container_y = 200
        
        # 图标
        icon_font = pygame.font.SysFont(None, 120)
        icon = icon_font.render("?", True, self.colors['text_dim'])
        icon_rect = icon.get_rect(center=(self.width // 2, container_y + 80))
        self.screen.blit(icon, icon_rect)
        
        # 提示文字
        messages = [
            ("暂无游戏", self.subtitle_font, container_y + 180),
            ("请将游戏放入 games/ 目录", self.normal_font, container_y + 220),
        ]
        
        for text, font, y in messages:
            rendered = font.render(text, True, self.colors['text_dim'])
            rect = rendered.get_rect(center=(self.width // 2, y))
            self.screen.blit(rendered, rect)
    
    def run(self) -> Optional[str]:
        """
        运行主菜单
        
        Returns:
            选中的游戏ID，如果退出返回None
        """
        self.running = True
        self.selected_game = None
        clock = pygame.time.Clock()
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.selected_game = None
                    break
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                        self.selected_game = None
                        break
                
                self.handle_event(event)
            
            self.draw()
            pygame.display.flip()
            clock.tick(60)
        
        return self.selected_game


class SteamGameCard(Button):
    """
    Steam风格游戏卡片
    
    大卡片，包含游戏图标、名称、描述
    """
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 game_info: GameInfo,
                 on_click: Optional[Callable] = None):
        """初始化Steam风格游戏卡片"""
        self.game_info = game_info
        self.base_y = y  # 保存原始Y坐标用于悬停动画
        
        # Steam风格配色
        self.bg_color = (35, 50, 70)
        self.hover_color = (42, 59, 82)
        self.text_color = (255, 255, 255)
        self.text_dim = (141, 173, 206)
        self.accent_color = (102, 192, 244)
        
        # 加载字体
        fonts_to_try = ['microsoftyahei', 'microsoft yahei', 'simhei', 'simsun']
        font_found = False
        
        for font_name in fonts_to_try:
            try:
                self.title_font = pygame.font.SysFont(font_name, 28, bold=True)
                self.desc_font = pygame.font.SysFont(font_name, 18)
                self.info_font = pygame.font.SysFont(font_name, 16)
                font_found = True
                break
            except:
                continue
        
        if not font_found:
            self.title_font = pygame.font.Font(None, 28)
            self.desc_font = pygame.font.Font(None, 18)
            self.info_font = pygame.font.Font(None, 16)
        
        super().__init__(
            x, y, width, height,
            text="",
            bg_color=self.bg_color,
            hover_color=self.hover_color,
            on_click=on_click
        )
    
    def draw(self, screen: pygame.Surface):
        """绘制Steam风格游戏卡片"""
        # 悬停动画 - 卡片上移
        current_rect = self.rect.copy()
        if self.is_hovered:
            current_rect.y -= 6
        
        # 投影效果
        if self.is_hovered:
            shadow_rect = current_rect.copy()
            shadow_rect.y += 8
            shadow_surface = pygame.Surface((current_rect.width, current_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surface, (0, 0, 0, 80), shadow_surface.get_rect(), border_radius=4)
            screen.blit(shadow_surface, shadow_rect)
        
        # 卡片背景
        color = self.hover_color if self.is_hovered else self.bg_color
        pygame.draw.rect(screen, color, current_rect, border_radius=4)
        
        # 顶部强调色条（悬停时显示）
        if self.is_hovered:
            accent_rect = pygame.Rect(current_rect.x, current_rect.y, current_rect.width, 3)
            pygame.draw.rect(screen, self.accent_color, accent_rect)
        
        # 左侧图标区域
        icon_area_width = 150
        icon_area_rect = pygame.Rect(current_rect.x, current_rect.y, icon_area_width, current_rect.height)
        
        # 绘制图标
        icon_size = 100
        icon_x = current_rect.x + (icon_area_width - icon_size) // 2
        icon_y = current_rect.y + (current_rect.height - icon_size) // 2
        self._draw_game_icon(screen, icon_x, icon_y, icon_size)
        
        # 右侧信息区域
        info_x = current_rect.x + icon_area_width + 20
        info_y = current_rect.y + 30
        
        # 游戏名称
        title = self.title_font.render(self.game_info.name[:25], True, self.text_color)
        screen.blit(title, (info_x, info_y))
        
        # 游戏描述
        desc_y = info_y + 40
        max_desc_length = 50
        desc_text = self.game_info.description
        if len(desc_text) > max_desc_length:
            desc_text = desc_text[:max_desc_length] + "..."
        desc = self.desc_font.render(desc_text, True, self.text_dim)
        screen.blit(desc, (info_x, desc_y))
        
        # 底部信息（版本和作者）
        info_y_bottom = current_rect.y + current_rect.height - 40
        version_text = f"版本 {self.game_info.version}"
        version = self.info_font.render(version_text, True, self.text_dim)
        screen.blit(version, (info_x, info_y_bottom))
        
        author_text = f"作者: {self.game_info.author}"
        author = self.info_font.render(author_text, True, self.text_dim)
        screen.blit(author, (info_x + 150, info_y_bottom))
    
    def _draw_game_icon(self, screen: pygame.Surface, x: int, y: int, size: int):
        """绘制游戏图标"""
        if self.game_info.icon_path:
            try:
                icon = pygame.image.load(self.game_info.icon_path)
                icon = pygame.transform.scale(icon, (size, size))
                screen.blit(icon, (x, y))
                return
            except:
                pass
        
        # 默认图标 - 渐变方块
        rect = pygame.Rect(x, y, size, size)
        
        # 渐变填充
        for i in range(size):
            progress = i / size
            color = (
                int(50 + progress * 30),
                int(70 + progress * 40),
                int(100 + progress * 60)
            )
            line_rect = pygame.Rect(x, y + i, size, 1)
            pygame.draw.rect(screen, color, line_rect)
        
        # 图标文字
        icon_text = "GAME"
        try:
            icon_font = pygame.font.SysFont('arial', 20, bold=True)
        except:
            icon_font = pygame.font.Font(None, 20)
        
        text = icon_font.render(icon_text, True, (200, 200, 200))
        text_rect = text.get_rect(center=(x + size // 2, y + size // 2))
        screen.blit(text, text_rect)


# 使用示例
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1024, 768))
    pygame.display.set_caption("Steam风格主菜单")
    
    from game_platform.core.game_manager import GameManager
    manager = GameManager()
    manager.discover_games()
    
    menu = MainMenu(screen, manager)
    selected_game = menu.run()
    
    if selected_game:
        print(f"\n启动游戏: {selected_game}")
    else:
        print("\n用户退出")
    
    pygame.quit()
