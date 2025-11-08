"""
五子棋游戏 - 人机对战

玩家执黑棋先手，AI执白棋后手
"""

import pygame
import random
import threading
from game_platform.core.base_game import BaseGame
from typing import List, Tuple, Optional

# 导入AI模块
try:
    from .ai_player import GomokuAI
    from .ai_config import get_ai_mode, set_ai_mode, is_llm_available, AI_CONFIG
    AI_AVAILABLE = True
except ImportError as e:
    print(f"⚠ AI模块加载失败: {e}")
    AI_AVAILABLE = False

# 导入设置菜单
try:
    from game_platform.ui.settings_menu import SettingsMenu
    SETTINGS_AVAILABLE = True
except ImportError as e:
    print(f"⚠ 设置菜单加载失败: {e}")
    SETTINGS_AVAILABLE = False

# 游戏信息
GAME_INFO = {
    "name": "五子棋",
    "description": "经典五子棋游戏，人机对战",
    "version": "1.0.0",
    "author": "游戏平台开发团队"
}


class GomokuGame(BaseGame):
    """五子棋游戏类"""
    
    # 标记为游戏类
    is_game_class = True
    
    # 棋盘配置
    BOARD_SIZE = 15  # 15x15棋盘
    CELL_SIZE = 40   # 每格大小
    
    # 棋子类型
    EMPTY = 0
    BLACK = 1  # 玩家
    WHITE = 2  # AI
    
    # 颜色配置 - 更美观的配色
    COLOR_BG = (220, 179, 92)           # 棋盘背景色
    COLOR_BG_DARK = (200, 159, 72)      # 棋盘阴影色
    COLOR_LINE = (50, 40, 30)           # 棋盘线条（深棕色）
    COLOR_BLACK = (20, 20, 20)          # 黑棋主色
    COLOR_BLACK_LIGHT = (60, 60, 60)    # 黑棋高光
    COLOR_WHITE = (245, 245, 245)       # 白棋主色
    COLOR_WHITE_DARK = (200, 200, 200)  # 白棋阴影
    COLOR_LAST_MOVE = (255, 80, 80)     # 上一步标记（柔和红）
    COLOR_TEXT = (255, 255, 255)
    COLOR_PANEL = (40, 50, 60)          # 侧边栏背景
    COLOR_BUTTON = (50, 150, 250)       # 按钮颜色
    COLOR_BUTTON_HOVER = (70, 170, 255) # 按钮悬停颜色
    COLOR_BUTTON_TEXT = (255, 255, 255) # 按钮文字颜色
    
    class Button:
        """简单的按钮类"""
        def __init__(self, x, y, width, height, text, color, hover_color, text_color, font):
            self.rect = pygame.Rect(x, y, width, height)
            self.text = text
            self.color = color
            self.hover_color = hover_color
            self.text_color = text_color
            self.font = font
            self.hovered = False
        
        def update(self, mouse_pos):
            """更新按钮状态"""
            self.hovered = self.rect.collidepoint(mouse_pos)
        
        def draw(self, screen):
            """绘制按钮"""
            color = self.hover_color if self.hovered else self.color
            pygame.draw.rect(screen, color, self.rect, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255), self.rect, 2, border_radius=8)
            
            text_surf = self.font.render(self.text, True, self.text_color)
            text_rect = text_surf.get_rect(center=self.rect.center)
            screen.blit(text_surf, text_rect)
        
        def is_clicked(self, mouse_pos):
            """检查是否被点击"""
            return self.rect.collidepoint(mouse_pos)
    
    def init_game(self):
        """初始化游戏"""
        print("=" * 50)
        print("五子棋游戏初始化开始...")
        print("=" * 50)
        
        # 计算棋盘位置（居中偏左，右侧留出双栏面板）
        self.info_panel_width = 280  # 游戏信息面板宽度
        self.ai_panel_width = 400     # AI思考面板宽度
        self.panel_width = self.info_panel_width + self.ai_panel_width  # 总宽度
        board_total_size = self.BOARD_SIZE * self.CELL_SIZE
        self.board_offset_x = (self.width - self.panel_width - board_total_size) // 2
        self.board_offset_y = (self.height - board_total_size) // 2
        
        # AI思考记录滚动位置
        self.ai_log_scroll = 0  # 滚动偏移量（行数）
        self.ai_log_max_visible = 25  # 最多显示行数
        
        # 加载字体（只在首次初始化时加载）
        if not hasattr(self, 'font_large'):
            self._load_fonts()
        
        # 加载统计数据（只在首次初始化时加载）
        if not hasattr(self, 'stats'):
            self._load_stats()
        
        # 重置游戏状态
        self._reset_game()
        
        # 创建按钮
        self._create_buttons()
        
        print("✓ 五子棋游戏初始化完成")
        print("=" * 50)
    
    def _reset_game(self):
        """重置游戏状态"""
        # 初始化棋盘
        self.board = [[self.EMPTY for _ in range(self.BOARD_SIZE)] 
                      for _ in range(self.BOARD_SIZE)]
        
        # 游戏状态
        self.current_player = self.BLACK  # 玩家先手
        self.game_over = False
        self.winner = None
        self.last_move = None  # 记录最后一步
        self.move_history = []  # 移动历史
        
        # AI思考状态（清理旧状态）
        if hasattr(self, 'ai_thread') and self.ai_thread is not None:
            if self.ai_thread.is_alive():
                print("⚠ 清理旧的AI线程")
                # daemon线程会自动清理，只需重置引用
        
        self.ai_thinking = False  # AI是否正在思考
        self.ai_think_start_time = 0  # AI开始思考的时间
        self.ai_min_think_time = 1.0  # AI最小思考时间（秒）- 减少到1秒
        self.ai_move_ready = None  # AI准备好的下棋位置
        self.ai_calculating = False  # AI是否正在计算（线程标志）
        self.ai_thread = None  # AI计算线程
        
        # AI思考历史
        self.ai_thinking_log = []  # 存储AI的思考内容
        self.ai_move_history = []  # 存储AI的落子历史（最近5步）
        self.max_log_lines = 5  # 最多显示的日志行数
        
        # 动画状态
        self.piece_animations = {}  # {(row, col): animation_progress}
        self.animation_speed = 0.15  # 动画速度
        
        # 焦点状态提示
        self.focus_indicator_alpha = 255
        self.focus_indicator_fade = True
        self.last_key_press = None
        self.key_press_time = 0
        
        # 从数据库加载AI配置
        self._load_ai_config_from_db()
        
        # 初始化AI
        if AI_AVAILABLE:
            self.ai = GomokuAI(self.BOARD_SIZE)
        else:
            self.ai = None
    
    def _load_ai_config_from_db(self):
        """从数据库加载AI配置"""
        if not AI_AVAILABLE:
            return
        
        # 从数据库加载设置
        ai_mode = self.db.get_setting('gomoku_ai_mode', 'simple')
        api_key = self.db.get_setting('gomoku_api_key', '')
        api_base = self.db.get_setting('gomoku_api_base', 'https://api.openai.com/v1')
        api_model = self.db.get_setting('gomoku_api_model', 'gpt-3.5-turbo')
        
        # 应用到AI配置
        AI_CONFIG['mode'] = ai_mode
        if api_key:
            AI_CONFIG['openai']['api_key'] = api_key
            AI_CONFIG['openai']['base_url'] = api_base
            AI_CONFIG['openai']['model'] = api_model
        
        print(f"✓ AI配置已加载: {ai_mode}")
    
    def _load_fonts(self):
        """加载字体"""
        fonts_to_try = ['microsoftyahei', 'microsoft yahei', 'simhei', 'simsun']
        
        for font_name in fonts_to_try:
            try:
                self.font_large = pygame.font.SysFont(font_name, 32, bold=True)
                self.font_medium = pygame.font.SysFont(font_name, 24)
                self.font_small = pygame.font.SysFont(font_name, 20)
                print(f"✓ 使用字体: {font_name}")
                return
            except:
                continue
        
        # 使用默认字体
        self.font_large = pygame.font.Font(None, 32)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 20)
        print("⚠ 使用默认字体")
    
    def _load_stats(self):
        """加载游戏统计数据"""
        self.stats = {
            'wins': self.db.get_game_data('gomoku', 'wins', 0),
            'losses': self.db.get_game_data('gomoku', 'losses', 0),
            'draws': self.db.get_game_data('gomoku', 'draws', 0),
        }
    
    def _save_stats(self):
        """保存游戏统计数据"""
        self.db.set_game_data('gomoku', 'wins', self.stats['wins'])
        self.db.set_game_data('gomoku', 'losses', self.stats['losses'])
        self.db.set_game_data('gomoku', 'draws', self.stats['draws'])
    
    def _create_buttons(self):
        """创建UI按钮（集成到左侧信息面板底部）"""
        # 按钮位置（在左侧信息面板底部）
        panel_start_x = self.width - self.panel_width
        button_x = panel_start_x + 15
        button_width = self.info_panel_width - 30
        button_height = 45
        button_y_start = self.height - 180  # 从底部开始布局
        button_spacing = 60
        
        # 创建按钮
        self.buttons = []
        
        # 重新开始按钮
        restart_btn = self.Button(
            button_x, button_y_start,
            button_width, button_height,
            "🔄 重新开始",
            (50, 100, 180), (70, 120, 200),  # 蓝色系
            self.COLOR_BUTTON_TEXT, self.font_medium
        )
        self.buttons.append(('restart', restart_btn))
        
        # 设置按钮
        settings_btn = self.Button(
            button_x, button_y_start + button_spacing,
            button_width, button_height,
            "⚙️ AI设置",
            (60, 120, 60), (80, 150, 80),  # 绿色系
            self.COLOR_BUTTON_TEXT, self.font_medium
        )
        self.buttons.append(('settings', settings_btn))
        
        print("✓ 按钮已创建（集成到左侧面板）")
    
    def handle_event(self, event):
        """处理事件"""
        # 鼠标滚轮 - 滚动AI思考记录
        if event.type == pygame.MOUSEWHEEL:
            mouse_pos = pygame.mouse.get_pos()
            # 检查鼠标是否在AI思考面板区域
            ai_panel_x = self.width - self.ai_panel_width
            if mouse_pos[0] >= ai_panel_x:
                # 向上滚动（event.y > 0）显示更早的记录
                # 向下滚动（event.y < 0）显示更新的记录
                scroll_speed = 3  # 每次滚动的行数
                self.ai_log_scroll -= event.y * scroll_speed
                
                # 限制滚动范围
                max_scroll = max(0, len(self.ai_thinking_log) - self.ai_log_max_visible)
                self.ai_log_scroll = max(0, min(self.ai_log_scroll, max_scroll))
                return True
        
        # 鼠标点击
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            
            # 检查按钮点击
            for button_name, button in self.buttons:
                if button.is_clicked(mouse_pos):
                    print(f"✓ 点击按钮: {button_name}")
                    if button_name == 'restart':
                        self._reset_game()
                    # elif button_name == 'undo':  # 已禁用悔棋功能
                    #     if len(self.move_history) >= 2 and not self.game_over:
                    #         self._undo_move()
                    #         self._undo_move()
                    #     else:
                    #         print("⚠ 无法悔棋")
                    elif button_name == 'settings':
                        if SETTINGS_AVAILABLE:
                            try:
                                self._open_settings()
                            except Exception as e:
                                print(f"⚠ 设置打开失败: {e}")
                        else:
                            print("⚠ 设置不可用")
                    return True
            
            # 棋盘点击落子
            if not self.game_over:
                row, col = self._get_board_position(mouse_pos[0], mouse_pos[1])
                
                if row is not None and col is not None:
                    # 如果AI正在思考，给出提示
                    if self.ai_thinking:
                        print("⚠ 请等待AI思考完成...")
                    # 只有轮到玩家且AI不在思考时才能下棋
                    elif self.current_player == self.BLACK:
                        if self.board[row][col] == self.EMPTY:
                            self._make_move(row, col, self.BLACK)
                            if not self.game_over:
                                # 记录用户落子
                                pos_str = f"{chr(65+col)}{row+1}"
                                self._add_ai_log(f"玩家落子: {pos_str}")
                                
                                # 切换到AI，开始AI思考
                                self.current_player = self.WHITE
                                self.ai_thinking = True
                                self.ai_think_start_time = pygame.time.get_ticks() / 1000.0
                                print("▶ AI开始思考...")
        
        return True
    
    def update(self):
        """更新游戏状态"""
        # 更新按钮状态（鼠标悬停）
        mouse_pos = pygame.mouse.get_pos()
        for _, button in self.buttons:
            button.update(mouse_pos)
        
        # 更新棋子动画
        self._update_animations()
        
        # AI思考逻辑
        if not self.game_over and self.current_player == self.WHITE and self.ai_thinking:
            current_time = pygame.time.get_ticks() / 1000.0
            
            # 如果还没有开始计算，启动后台线程计算
            if self.ai_move_ready is None and not self.ai_calculating:
                # 防止重复启动线程
                if self.ai_thread is None or not self.ai_thread.is_alive():
                    print("🤔 AI正在分析棋局...")
                    self._add_ai_log("正在分析棋局...")
                    
                    # 记录AI模式
                    ai_mode = get_ai_mode() if AI_AVAILABLE else 'simple'
                    if ai_mode == 'llm':
                        self._add_ai_log("🏆 职业九段棋手模式")
                        self._add_ai_log("豆包AI驱动")
                    else:
                        self._add_ai_log("简单规则AI")
                    
                    # 启动后台线程计算AI落子（不阻塞主线程）
                    self.ai_thread = threading.Thread(target=self._calculate_ai_move_async, daemon=True)
                    self.ai_thread.start()
                else:
                    print("⚠ AI线程已在运行，等待完成")
            
            # 检查AI是否计算完成，且达到最小思考时间
            elapsed = current_time - self.ai_think_start_time
            if self.ai_move_ready is not None and elapsed >= self.ai_min_think_time:
                # 先重置AI思考状态（防止重复触发）
                self.ai_thinking = False
                ai_calculating_tmp = self.ai_calculating
                self.ai_calculating = False
                move_ready_tmp = self.ai_move_ready
                self.ai_move_ready = None
                
                # 执行AI落子
                row, col = move_ready_tmp
                self._make_move(row, col, self.WHITE)
                
                # 只有游戏未结束才切换玩家
                if not self.game_over:
                    self.current_player = self.BLACK
                    
                    # 记录AI落子历史
                    move_count = len([m for m in self.move_history if m[2] == self.WHITE])
                    self._add_ai_move(move_count, row, col)
                    self._add_ai_log(f"✓ 落子完成")
                    
                    print(f"▼ AI落子完成，轮到玩家")
                else:
                    print(f"▼ AI落子完成，游戏结束")
            
            # 如果AI计算失败（无可用落子），也要结束思考
            elif not self.ai_calculating and self.ai_move_ready is None and elapsed > 2.0:
                # 等待2秒还没结果，可能出错了
                print("⚠ AI计算超时或失败")
                self.ai_thinking = False
                self.ai_calculating = False
    
    def _calculate_ai_move_async(self):
        """在后台线程中计算AI落子"""
        try:
            self.ai_calculating = True
            print("🔄 AI后台计算开始...")
            
            # 在后台线程中调用AI
            row, col = self._ai_move()
            
            if row is not None and col is not None:
                # 🔥 关键安全检查：确认该位置确实为空
                if self.board[row][col] == self.EMPTY:
                    self.ai_move_ready = (row, col)
                    print(f"✓ AI计算完成: ({row}, {col})")
                    self._add_ai_log(f"已完成分析")
                    self._add_ai_log(f"目标位置: {chr(65+col)}{row+1}")
                else:
                    print(f"❌ AI返回位置 ({row}, {col}) 已被占用，状态: {self.board[row][col]}")
                    self._add_ai_log(f"错误：位置已占用")
                    # 尝试使用简单AI作为备用
                    print("🔄 使用备用简单AI...")
                    from .ai_player import GomokuAI
                    backup_ai = GomokuAI(self.board_size)
                    row2, col2 = backup_ai._simple_move(self.board, self.WHITE, self.last_move)
                    if row2 is not None and self.board[row2][col2] == self.EMPTY:
                        self.ai_move_ready = (row2, col2)
                        print(f"✓ 备用AI找到位置: ({row2}, {col2})")
            else:
                print("⚠ AI无法找到落子位置")
                self._add_ai_log("无可用落子位置")
        except Exception as e:
            print(f"❌ AI计算出错: {e}")
            import traceback
            traceback.print_exc()
            self._add_ai_log(f"计算出错: {str(e)}")
        finally:
            self.ai_calculating = False
            print("🔄 AI后台计算结束")
    
    def _add_ai_log(self, message: str):
        """添加AI思考日志（保留完整记录）"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        self.ai_thinking_log.append(f"{timestamp} {message}")
        
        # 自动滚动到最新记录（如果接近底部）
        total_logs = len(self.ai_thinking_log)
        max_scroll = max(0, total_logs - self.ai_log_max_visible)
        # 如果当前滚动位置接近底部（最后3行内），则自动滚动
        if self.ai_log_scroll >= max_scroll - 3:
            self.ai_log_scroll = max_scroll
    
    def _add_ai_move(self, move_num: int, row: int, col: int):
        """添加AI落子历史"""
        # 将坐标转换为棋谱格式（如 H8）
        pos_str = f"{chr(65+col)}{row+1}"
        self.ai_move_history.append(f"第{move_num}手: {pos_str}")
        # 只保留最近5步
        if len(self.ai_move_history) > 5:
            self.ai_move_history.pop(0)
    
    def _update_animations(self):
        """更新棋子动画"""
        finished = []
        for pos, progress in self.piece_animations.items():
            new_progress = progress + self.animation_speed
            if new_progress >= 1.0:
                finished.append(pos)
            else:
                self.piece_animations[pos] = new_progress
        
        # 移除完成的动画
        for pos in finished:
            del self.piece_animations[pos]
    
    def draw(self):
        """绘制游戏"""
        # 背景
        self.screen.fill((30, 35, 45))
        
        # 绘制棋盘
        self._draw_board()
        
        # 绘制棋子
        self._draw_pieces()
        
        # 如果AI正在思考，绘制棋盘遮罩
        if self.ai_thinking and not self.game_over:
            self._draw_thinking_overlay()
        
        # 绘制信息面板
        self._draw_info_panel()
        
        # 绘制按钮（在游戏结束提示之前）
        for _, button in self.buttons:
            button.draw(self.screen)
        
        # 绘制游戏结束提示（覆盖在最上层）
        if self.game_over:
            self._draw_game_over()
    
    def _draw_board(self):
        """绘制棋盘（美化版）"""
        # 棋盘背景 - 带渐变和边框
        board_rect = pygame.Rect(
            self.board_offset_x - self.CELL_SIZE // 2,
            self.board_offset_y - self.CELL_SIZE // 2,
            self.BOARD_SIZE * self.CELL_SIZE,
            self.BOARD_SIZE * self.CELL_SIZE
        )
        
        # 绘制木纹渐变背景
        for i in range(board_rect.height):
            progress = i / board_rect.height
            color = (
                int(self.COLOR_BG[0] - progress * 20),
                int(self.COLOR_BG[1] - progress * 20),
                int(self.COLOR_BG[2] - progress * 10)
            )
            pygame.draw.line(
                self.screen, 
                color, 
                (board_rect.x, board_rect.y + i), 
                (board_rect.x + board_rect.width, board_rect.y + i)
            )
        
        # 外边框 - 立体效果
        pygame.draw.rect(self.screen, (180, 139, 52), board_rect, 6, border_radius=3)
        pygame.draw.rect(self.screen, (140, 99, 32), board_rect, 3, border_radius=3)
        
        # 绘制网格线 - 更细腻
        for i in range(self.BOARD_SIZE):
            # 横线
            start_x = self.board_offset_x
            end_x = self.board_offset_x + (self.BOARD_SIZE - 1) * self.CELL_SIZE
            y = self.board_offset_y + i * self.CELL_SIZE
            
            # 主线
            pygame.draw.line(self.screen, self.COLOR_LINE, (start_x, y), (end_x, y), 2)
            # 阴影线（增加立体感）
            pygame.draw.line(self.screen, self.COLOR_BG_DARK, (start_x, y + 1), (end_x, y + 1), 1)
            
            # 竖线
            start_y = self.board_offset_y
            end_y = self.board_offset_y + (self.BOARD_SIZE - 1) * self.CELL_SIZE
            x = self.board_offset_x + i * self.CELL_SIZE
            
            # 主线
            pygame.draw.line(self.screen, self.COLOR_LINE, (x, start_y), (x, end_y), 2)
            # 阴影线
            pygame.draw.line(self.screen, self.COLOR_BG_DARK, (x + 1, start_y), (x + 1, end_y), 1)
        
        # 绘制天元和星位 - 更精致
        star_positions = [(3, 3), (3, 11), (11, 3), (11, 11), (7, 7)]
        for row, col in star_positions:
            x = self.board_offset_x + col * self.CELL_SIZE
            y = self.board_offset_y + row * self.CELL_SIZE
            # 外圈
            pygame.draw.circle(self.screen, self.COLOR_LINE, (x, y), 6)
            # 内圈
            pygame.draw.circle(self.screen, self.COLOR_BG, (x, y), 4)
    
    def _draw_pieces(self):
        """绘制棋子（美化版，带动画）"""
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                piece = self.board[row][col]
                if piece != self.EMPTY:
                    x = self.board_offset_x + col * self.CELL_SIZE
                    y = self.board_offset_y + row * self.CELL_SIZE
                    
                    # 获取动画进度
                    animation_progress = self.piece_animations.get((row, col), 1.0)
                    
                    # 计算棋子大小（动画缩放）
                    base_radius = self.CELL_SIZE // 2 - 3
                    if animation_progress < 1.0:
                        # 缩放动画：从0到1，带缓动效果
                        scale = self._ease_out_bounce(animation_progress)
                        radius = int(base_radius * scale)
                        alpha = int(255 * animation_progress)
                    else:
                        radius = base_radius
                        alpha = 255
                    
                    if radius > 0:
                        # 绘制棋子阴影
                        shadow_offset = 3
                        shadow_surface = pygame.Surface((radius * 2 + 10, radius * 2 + 10), pygame.SRCALPHA)
                        pygame.draw.circle(
                            shadow_surface, 
                            (0, 0, 0, 60), 
                            (radius + 5, radius + 5), 
                            radius
                        )
                        self.screen.blit(shadow_surface, (x - radius - 5 + shadow_offset, y - radius - 5 + shadow_offset))
                        
                        if piece == self.BLACK:
                            # 黑棋 - 渐变效果
                            self._draw_gradient_piece(x, y, radius, 
                                                      self.COLOR_BLACK, 
                                                      self.COLOR_BLACK_LIGHT, 
                                                      alpha)
                        else:
                            # 白棋 - 渐变效果
                            self._draw_gradient_piece(x, y, radius, 
                                                      self.COLOR_WHITE, 
                                                      self.COLOR_WHITE_DARK, 
                                                      alpha)
                        
                        # 标记最后一步 - 脉动效果
                        if self.last_move and self.last_move == (row, col):
                            pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500.0
                            marker_size = int(6 + pulse * 3)
                            marker_alpha = int(200 - pulse * 50)
                            marker_surface = pygame.Surface((marker_size * 2, marker_size * 2), pygame.SRCALPHA)
                            pygame.draw.circle(
                                marker_surface, 
                                (*self.COLOR_LAST_MOVE, marker_alpha), 
                                (marker_size, marker_size), 
                                marker_size
                            )
                            self.screen.blit(marker_surface, (x - marker_size, y - marker_size))
    
    def _draw_gradient_piece(self, x: int, y: int, radius: int, 
                            color_center: Tuple[int, int, int], 
                            color_edge: Tuple[int, int, int], 
                            alpha: int):
        """绘制渐变棋子"""
        # 创建临时Surface
        piece_surface = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
        center_x = radius + 2
        center_y = radius + 2
        
        # 绘制渐变（从中心到边缘）
        for r in range(radius, 0, -1):
            progress = (radius - r) / radius
            color = (
                int(color_center[0] + (color_edge[0] - color_center[0]) * progress),
                int(color_center[1] + (color_edge[1] - color_center[1]) * progress),
                int(color_center[2] + (color_edge[2] - color_center[2]) * progress),
                alpha
            )
            pygame.draw.circle(piece_surface, color, (center_x, center_y), r)
        
        # 绘制高光
        highlight_offset_x = -radius // 4
        highlight_offset_y = -radius // 3
        highlight_size = radius // 3
        highlight_surface = pygame.Surface((highlight_size * 2, highlight_size * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            highlight_surface, 
            (255, 255, 255, int(80 * (alpha / 255))), 
            (highlight_size, highlight_size), 
            highlight_size
        )
        piece_surface.blit(
            highlight_surface, 
            (center_x + highlight_offset_x - highlight_size, 
             center_y + highlight_offset_y - highlight_size)
        )
        
        # 绘制边缘
        edge_color = (30, 30, 30, alpha) if color_center == self.COLOR_BLACK else (150, 150, 150, alpha)
        pygame.draw.circle(piece_surface, edge_color, (center_x, center_y), radius, 2)
        
        # 绘制到屏幕
        self.screen.blit(piece_surface, (x - radius - 2, y - radius - 2))
    
    def _ease_out_bounce(self, t: float) -> float:
        """缓动函数 - 弹跳效果"""
        if t < 0.5:
            return 2 * t * t
        else:
            return 1 - 2 * (1 - t) * (1 - t)
    
    def _draw_info_panel(self):
        """绘制双栏信息面板（左：游戏信息 | 右：AI思考记录）"""
        panel_start_x = self.width - self.panel_width
        
        # 绘制左侧游戏信息面板
        self._draw_game_info_panel(panel_start_x)
        
        # 绘制右侧AI思考面板
        ai_panel_x = panel_start_x + self.info_panel_width
        self._draw_ai_thinking_panel(ai_panel_x)
    
    def _draw_game_info_panel(self, panel_x):
        """绘制左侧游戏信息面板"""
        # 背景 - 深色卡片样式
        panel_rect = pygame.Rect(panel_x, 0, self.info_panel_width, self.height)
        pygame.draw.rect(self.screen, (30, 35, 40), panel_rect)
        
        # 右边框分隔线
        pygame.draw.line(self.screen, (60, 65, 70), 
                        (panel_x + self.info_panel_width - 1, 0),
                        (panel_x + self.info_panel_width - 1, self.height), 2)
        
        y_offset = 40
        
        # 标题卡片
        title = self.font_large.render("五子棋", True, (255, 200, 50))
        self.screen.blit(title, (panel_x + 20, y_offset))
        y_offset += 70
        
        # 当前回合卡片
        card_rect = pygame.Rect(panel_x + 15, y_offset, self.info_panel_width - 30, 80)
        pygame.draw.rect(self.screen, (40, 45, 50), card_rect, border_radius=10)
        
        if not self.game_over:
            if self.ai_thinking:
                turn_text = "AI思考中"
                turn_color = (255, 180, 50)
                current_time = pygame.time.get_ticks() / 1000.0
                pulse = abs(((current_time * 2) % 2) - 1)
                turn_color = tuple(int(c * (0.6 + 0.4 * pulse)) for c in turn_color)
                icon = "🤔"
            elif self.current_player == self.BLACK:
                turn_text = "玩家回合"
                turn_color = (100, 255, 150)
                icon = "●"
            else:
                turn_text = "AI回合"
                turn_color = (150, 200, 255)
                icon = "○"
        else:
            turn_text = "游戏结束"
            turn_color = (255, 100, 100)
            icon = "🏁"
        
        # 图标
        icon_text = self.font_large.render(icon, True, turn_color)
        self.screen.blit(icon_text, (panel_x + 30, y_offset + 15))
        
        # 文字
        turn = self.font_medium.render(turn_text, True, turn_color)
        self.screen.blit(turn, (panel_x + 75, y_offset + 25))
        
        y_offset += 95
        
        # AI模式卡片
        if AI_AVAILABLE:
            card_rect = pygame.Rect(panel_x + 15, y_offset, self.info_panel_width - 30, 50)
            ai_mode = get_ai_mode()
            if ai_mode == 'llm':
                pygame.draw.rect(self.screen, (30, 60, 40), card_rect, border_radius=8)
                pygame.draw.rect(self.screen, (100, 255, 150), card_rect, 2, border_radius=8)
                ai_text = "🏆 职业九段模式"
                ai_color = (100, 255, 150)
            else:
                pygame.draw.rect(self.screen, (40, 45, 50), card_rect, border_radius=8)
                pygame.draw.rect(self.screen, (150, 150, 150), card_rect, 2, border_radius=8)
                ai_text = "简单AI模式"
                ai_color = (200, 200, 200)
            
            ai_label = self.font_small.render(ai_text, True, ai_color)
            ai_label_rect = ai_label.get_rect(center=(panel_x + self.info_panel_width // 2, y_offset + 25))
            self.screen.blit(ai_label, ai_label_rect)
            y_offset += 65
        
        # 最近落子卡片
        title = self.font_medium.render("最近落子", True, (200, 200, 200))
        self.screen.blit(title, (panel_x + 20, y_offset))
        y_offset += 35
        
        card_rect = pygame.Rect(panel_x + 15, y_offset, self.info_panel_width - 30, 90)
        pygame.draw.rect(self.screen, (40, 45, 50), card_rect, border_radius=8)
        
        if self.ai_move_history:
            move_y = y_offset + 10
            for move in self.ai_move_history[-3:]:
                text = self.font_small.render(move, True, (180, 220, 255))
                self.screen.blit(text, (panel_x + 25, move_y))
                move_y += 24
        else:
            hint = self.font_small.render("暂无记录", True, (120, 120, 120))
            hint_rect = hint.get_rect(center=(panel_x + self.info_panel_width // 2, y_offset + 45))
            self.screen.blit(hint, hint_rect)
        
        y_offset += 110
        
        # 战绩统计卡片
        title = self.font_medium.render("战绩统计", True, (200, 200, 200))
        self.screen.blit(title, (panel_x + 20, y_offset))
        y_offset += 35
        
        card_rect = pygame.Rect(panel_x + 15, y_offset, self.info_panel_width - 30, 110)
        pygame.draw.rect(self.screen, (40, 45, 50), card_rect, border_radius=8)
        
        stats_y = y_offset + 15
        stats_items = [
            ("胜利", self.stats['wins'], (100, 255, 150)),
            ("失败", self.stats['losses'], (255, 100, 100)),
            ("平局", self.stats['draws'], (200, 200, 200)),
        ]
        
        for label, value, color in stats_items:
            label_text = self.font_small.render(f"{label}:", True, (180, 180, 180))
            value_text = self.font_medium.render(str(value), True, color)
            self.screen.blit(label_text, (panel_x + 30, stats_y))
            self.screen.blit(value_text, (panel_x + 100, stats_y - 3))
            stats_y += 30
        
        # 分隔线（按钮上方）
        separator_y = self.height - 200
        pygame.draw.line(self.screen, (60, 65, 70), 
                        (panel_x + 15, separator_y),
                        (panel_x + self.info_panel_width - 15, separator_y), 2)
        
        # 操作提示（按钮上方）
        hint = self.font_small.render("💡 鼠标滚轮可滚动AI记录", True, (100, 100, 100))
        hint_rect = hint.get_rect(center=(panel_x + self.info_panel_width // 2, separator_y + 15))
        self.screen.blit(hint, hint_rect)
        
        # 按钮由 draw() 方法统一绘制
    
    def _draw_ai_thinking_panel(self, panel_x):
        """绘制右侧AI思考记录面板（支持滚动）"""
        # 背景
        panel_rect = pygame.Rect(panel_x, 0, self.ai_panel_width, self.height)
        pygame.draw.rect(self.screen, (25, 30, 35), panel_rect)
        
        y_offset = 40
        
        # 标题
        title_text = "🧠 AI思考记录"
        title = self.font_large.render(title_text, True, (150, 200, 255))
        self.screen.blit(title, (panel_x + 20, y_offset))
        y_offset += 60
        
        # 提示信息
        if self.ai_thinking:
            hint = self.font_small.render("⏳ 实时记录中...", True, (255, 200, 100))
        else:
            hint = self.font_small.render(f"📝 共 {len(self.ai_thinking_log)} 条记录", True, (150, 150, 150))
        self.screen.blit(hint, (panel_x + 20, y_offset))
        y_offset += 35
        
        # 记录区域
        log_area_y = y_offset
        log_area_height = self.height - log_area_y - 20
        log_area_rect = pygame.Rect(panel_x + 10, log_area_y, self.ai_panel_width - 20, log_area_height)
        
        # 绘制背景
        pygame.draw.rect(self.screen, (35, 40, 45), log_area_rect, border_radius=10)
        
        # 设置裁剪区域（防止文字溢出）
        self.screen.set_clip(log_area_rect)
        
        # 显示思考日志（支持滚动）
        if self.ai_thinking_log:
            log_y = log_area_y + 15
            line_height = 22
            
            # 计算可见范围
            visible_logs = self.ai_thinking_log[self.ai_log_scroll:]
            
            for i, log in enumerate(visible_logs):
                if log_y + line_height > log_area_y + log_area_height:
                    break  # 超出可见范围
                
                # 解析日志（时间戳 + 内容）
                parts = log.split(' ', 1)
                if len(parts) == 2:
                    # 时间戳
                    time_text = self.font_small.render(parts[0], True, (100, 100, 100))
                    self.screen.blit(time_text, (panel_x + 20, log_y))
                    
                    # 内容（根据类型设置颜色）
                    content = parts[1]
                    if "职业九段" in content or "🏆" in content:
                        color = (255, 200, 100)
                    elif "豆包" in content:
                        color = (150, 200, 255)
                    elif "正在分析" in content:
                        color = (200, 200, 100)
                    elif "已完成" in content or "✓" in content:
                        color = (100, 255, 150)
                    elif "目标位置" in content or "落子" in content:
                        color = (150, 220, 255)
                    elif "错误" in content or "⚠" in content or "❌" in content:
                        color = (255, 100, 100)
                    else:
                        color = (200, 200, 200)
                    
                    # 文字可能很长，需要换行
                    max_width = self.ai_panel_width - 110
                    content_text = self.font_small.render(content, True, color)
                    if content_text.get_width() > max_width:
                        # 简单截断（TODO：更好的换行处理）
                        content = content[:50] + "..."
                        content_text = self.font_small.render(content, True, color)
                    
                    self.screen.blit(content_text, (panel_x + 95, log_y))
                else:
                    # 无时间戳的日志
                    text = self.font_small.render(log, True, (200, 200, 200))
                    self.screen.blit(text, (panel_x + 20, log_y))
                
                log_y += line_height
        else:
            # 没有记录时的提示
            hint = self.font_medium.render("等待AI对弈...", True, (100, 100, 100))
            hint_rect = hint.get_rect(center=(panel_x + self.ai_panel_width // 2, log_area_y + log_area_height // 2))
            self.screen.blit(hint, hint_rect)
        
        # 取消裁剪
        self.screen.set_clip(None)
        
        # 滚动条（如果内容超出）
        total_logs = len(self.ai_thinking_log)
        if total_logs > self.ai_log_max_visible:
            scrollbar_x = panel_x + self.ai_panel_width - 15
            scrollbar_height = log_area_height - 20
            scrollbar_y = log_area_y + 10
            
            # 滚动条背景
            pygame.draw.rect(self.screen, (50, 55, 60), 
                           (scrollbar_x, scrollbar_y, 5, scrollbar_height), border_radius=3)
            
            # 滚动条滑块
            thumb_height = max(30, scrollbar_height * self.ai_log_max_visible / total_logs)
            thumb_y = scrollbar_y + (scrollbar_height - thumb_height) * self.ai_log_scroll / (total_logs - self.ai_log_max_visible)
            pygame.draw.rect(self.screen, (100, 150, 200), 
                           (scrollbar_x, thumb_y, 5, thumb_height), border_radius=3)
    
    def _draw_thinking_overlay(self):
        """绘制AI思考时的棋盘遮罩"""
        # 创建半透明遮罩
        board_rect = pygame.Rect(
            self.board_offset_x - self.CELL_SIZE // 2,
            self.board_offset_y - self.CELL_SIZE // 2,
            self.BOARD_SIZE * self.CELL_SIZE,
            self.BOARD_SIZE * self.CELL_SIZE
        )
        
        # 半透明黑色遮罩
        overlay = pygame.Surface((board_rect.width, board_rect.height), pygame.SRCALPHA)
        
        # 计算脉冲效果
        current_time = pygame.time.get_ticks() / 1000.0
        pulse = abs(((current_time * 1.5) % 2) - 1)  # 0-1-0循环
        alpha = int(30 + 20 * pulse)  # 30-50之间变化
        
        overlay.fill((0, 0, 0, alpha))
        self.screen.blit(overlay, (board_rect.x, board_rect.y))
        
        # 在棋盘中心显示"思考中"文字
        center_x = board_rect.centerx
        center_y = board_rect.centery
        
        # 背景框
        text_bg_rect = pygame.Rect(center_x - 120, center_y - 40, 240, 80)
        text_bg_surface = pygame.Surface((text_bg_rect.width, text_bg_rect.height), pygame.SRCALPHA)
        text_bg_surface.fill((40, 50, 60, 200))
        self.screen.blit(text_bg_surface, (text_bg_rect.x, text_bg_rect.y))
        
        # 边框
        pygame.draw.rect(self.screen, (100, 150, 200), text_bg_rect, 3, border_radius=10)
        
        # 文字
        think_text = self.font_large.render("AI思考中", True, (255, 255, 255))
        think_rect = think_text.get_rect(center=(center_x, center_y - 10))
        self.screen.blit(think_text, think_rect)
        
        # 进度提示
        current_time = pygame.time.get_ticks() / 1000.0
        elapsed = current_time - self.ai_think_start_time
        remaining = max(0, self.ai_min_think_time - elapsed)
        
        if remaining > 0:
            progress_text = f"{remaining:.1f}秒"
        else:
            progress_text = "即将落子"
        
        progress = self.font_small.render(progress_text, True, (180, 220, 255))
        progress_rect = progress.get_rect(center=(center_x, center_y + 20))
        self.screen.blit(progress, progress_rect)
    
    def _draw_game_over(self):
        """绘制游戏结束提示"""
        # 半透明遮罩
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        # 结果文字
        if self.winner == self.BLACK:
            result_text = "你赢了！"
            color = (100, 255, 100)
        elif self.winner == self.WHITE:
            result_text = "AI获胜"
            color = (255, 100, 100)
        else:
            result_text = "平局"
            color = (200, 200, 200)
        
        # 绘制结果
        result = self.font_large.render(result_text, True, color)
        result_rect = result.get_rect(center=(self.width // 2, self.height // 2 - 40))
        self.screen.blit(result, result_rect)
        
        # 提示
        hint1 = self.font_medium.render("点击【重新开始】按钮继续", True, self.COLOR_TEXT)
        hint1_rect = hint1.get_rect(center=(self.width // 2, self.height // 2 + 20))
        self.screen.blit(hint1, hint1_rect)
        
        hint2 = self.font_small.render("或按 ESC 返回菜单", True, (180, 180, 180))
        hint2_rect = hint2.get_rect(center=(self.width // 2, self.height // 2 + 55))
        self.screen.blit(hint2, hint2_rect)
    
    def _get_board_position(self, mouse_x: int, mouse_y: int) -> Tuple[Optional[int], Optional[int]]:
        """将鼠标坐标转换为棋盘坐标"""
        # 计算相对棋盘的位置
        rel_x = mouse_x - self.board_offset_x
        rel_y = mouse_y - self.board_offset_y
        
        # 转换为行列
        col = round(rel_x / self.CELL_SIZE)
        row = round(rel_y / self.CELL_SIZE)
        
        # 检查是否在棋盘内
        if 0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE:
            return row, col
        
        return None, None
    
    def _make_move(self, row: int, col: int, player: int):
        """落子"""
        self.board[row][col] = player
        self.last_move = (row, col)
        self.move_history.append((row, col, player))
        
        # 启动落子动画
        self.piece_animations[(row, col)] = 0.0
        
        # 检查是否获胜
        if self._check_win(row, col, player):
            self.game_over = True
            self.winner = player
            
            # 更新统计
            if player == self.BLACK:
                self.stats['wins'] += 1
            else:
                self.stats['losses'] += 1
            self._save_stats()
            
            print(f"游戏结束！{'玩家' if player == self.BLACK else 'AI'}获胜")
        
        # 检查是否平局
        elif self._is_board_full():
            self.game_over = True
            self.winner = None
            self.stats['draws'] += 1
            self._save_stats()
            print("游戏结束！平局")
    
    def _undo_move(self):
        """悔棋"""
        if self.move_history:
            row, col, player = self.move_history.pop()
            self.board[row][col] = self.EMPTY
            
            # 移除动画
            if (row, col) in self.piece_animations:
                del self.piece_animations[(row, col)]
            
            if self.move_history:
                self.last_move = (self.move_history[-1][0], self.move_history[-1][1])
            else:
                self.last_move = None
            
            self.game_over = False
            self.winner = None
    
    def _check_win(self, row: int, col: int, player: int) -> bool:
        """检查是否五子连珠"""
        directions = [
            (0, 1),   # 横
            (1, 0),   # 竖
            (1, 1),   # 斜\
            (1, -1),  # 斜/
        ]
        
        for dx, dy in directions:
            count = 1  # 当前位置算1个
            
            # 正向计数
            for i in range(1, 5):
                r, c = row + dx * i, col + dy * i
                if 0 <= r < self.BOARD_SIZE and 0 <= c < self.BOARD_SIZE:
                    if self.board[r][c] == player:
                        count += 1
                    else:
                        break
                else:
                    break
            
            # 反向计数
            for i in range(1, 5):
                r, c = row - dx * i, col - dy * i
                if 0 <= r < self.BOARD_SIZE and 0 <= c < self.BOARD_SIZE:
                    if self.board[r][c] == player:
                        count += 1
                    else:
                        break
                else:
                    break
            
            if count >= 5:
                return True
        
        return False
    
    def _is_board_full(self) -> bool:
        """检查棋盘是否已满"""
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                if self.board[row][col] == self.EMPTY:
                    return False
        return True
    
    def _ai_move(self) -> Tuple[Optional[int], Optional[int]]:
        """AI落子"""
        # 使用新的AI系统
        if AI_AVAILABLE and self.ai:
            move = self.ai.get_move(self.board, self.WHITE, self.last_move)
            if move and move[0] is not None:
                return move
        
        # 备用：简单AI
        return self._fallback_ai_move()
    
    def _fallback_ai_move(self) -> Tuple[Optional[int], Optional[int]]:
        """备用简单AI"""
        # 检查获胜机会
        move = self._find_winning_move(self.WHITE)
        if move:
            return move
        
        # 检查防守机会
        move = self._find_winning_move(self.BLACK)
        if move:
            return move
        
        # 寻找进攻位置
        move = self._find_best_attack_move()
        if move:
            return move
        
        # 随机落子
        return self._random_move()
    
    def _find_winning_move(self, player: int) -> Optional[Tuple[int, int]]:
        """寻找能形成五连的位置"""
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                if self.board[row][col] == self.EMPTY:
                    # 尝试落子
                    self.board[row][col] = player
                    
                    if self._check_win(row, col, player):
                        self.board[row][col] = self.EMPTY
                        return (row, col)
                    
                    self.board[row][col] = self.EMPTY
        
        return None
    
    def _find_best_attack_move(self) -> Optional[Tuple[int, int]]:
        """寻找最佳进攻位置（靠近已有棋子）"""
        if not self.move_history:
            # 如果是第一步，落在中心附近
            center = self.BOARD_SIZE // 2
            return (center, center)
        
        # 收集所有空位及其评分
        candidates = []
        
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                if self.board[row][col] == self.EMPTY:
                    # 计算该位置周围的棋子数量
                    score = self._evaluate_position(row, col)
                    if score > 0:
                        candidates.append((score, row, col))
        
        if candidates:
            # 选择评分最高的位置
            candidates.sort(reverse=True)
            return (candidates[0][1], candidates[0][2])
        
        return None
    
    def _evaluate_position(self, row: int, col: int) -> int:
        """评估位置的价值"""
        score = 0
        
        # 检查周围是否有棋子
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                
                r, c = row + dr, col + dc
                if 0 <= r < self.BOARD_SIZE and 0 <= c < self.BOARD_SIZE:
                    if self.board[r][c] != self.EMPTY:
                        score += 1
        
        return score
    
    def _random_move(self) -> Optional[Tuple[int, int]]:
        """随机选择一个空位"""
        empty_positions = []
        
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                if self.board[row][col] == self.EMPTY:
                    empty_positions.append((row, col))
        
        if empty_positions:
            return random.choice(empty_positions)
        
        return None
    
    def _open_settings(self):
        """打开设置菜单"""
        if not SETTINGS_AVAILABLE:
            print("⚠ 设置菜单不可用")
            return
        
        # 创建并运行设置菜单
        settings_menu = SettingsMenu(self.screen, self.db)
        settings_menu.run()
        
        # 设置菜单关闭后，重新加载配置
        self._load_ai_config_from_db()
        
        # 重新初始化AI
        if AI_AVAILABLE:
            self.ai = GomokuAI(self.BOARD_SIZE)
        
        print("✓ 设置已应用")
    
    def cleanup(self):
        """清理资源"""
        print("五子棋游戏结束")
        super().cleanup()


# 导出游戏类
__all__ = ['GomokuGame', 'GAME_INFO']

