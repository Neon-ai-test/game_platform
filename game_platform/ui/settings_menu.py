"""
设置菜单UI模块

提供游戏平台的设置界面，包括AI配置
"""

import pygame
from typing import Optional, Dict
from game_platform.core.database import Database


class SettingsMenu:
    """设置菜单类"""
    
    def __init__(self, screen: pygame.Surface, db: Database):
        self.screen = screen
        self.db = db
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.running = True
        
        # 配色
        self.colors = {
            'background': (27, 40, 56),
            'panel': (35, 50, 70),
            'panel_hover': (42, 59, 82),
            'text': (255, 255, 255),
            'text_dim': (141, 173, 206),
            'accent': (102, 192, 244),
            'success': (100, 255, 150),
            'warning': (255, 180, 100),
            'border': (55, 62, 75),
        }
        
        # 初始化剪贴板支持
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
                pygame.scrap.set_mode(pygame.SCRAP_CLIPBOARD)
            print("✓ 剪贴板已初始化（支持Ctrl+V粘贴）")
        except Exception as e:
            print(f"⚠ 剪贴板初始化失败: {e}")
        
        # 加载字体
        self._load_fonts()
        
        # 加载设置
        self._load_settings()
        
        # UI状态
        self.selected_field = None
        self.input_text = ""
        self.message = ""
        self.message_color = self.colors['text']
        
        # 创建UI元素
        self._create_ui_elements()
    
    def _load_fonts(self):
        """加载字体"""
        fonts_to_try = ['microsoftyahei', 'microsoft yahei', 'simhei', 'simsun']
        
        for font_name in fonts_to_try:
            try:
                self.font_title = pygame.font.SysFont(font_name, 32, bold=True)
                self.font_large = pygame.font.SysFont(font_name, 24)
                self.font_medium = pygame.font.SysFont(font_name, 20)
                self.font_small = pygame.font.SysFont(font_name, 18)
                return
            except:
                continue
        
        self.font_title = pygame.font.Font(None, 32)
        self.font_large = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 20)
        self.font_small = pygame.font.Font(None, 18)
    
    def _load_settings(self):
        """从数据库加载设置"""
        # 豆包API固定地址
        DOUBAO_API_BASE = 'https://ark.cn-beijing.volces.com/api/v3'
        
        # 加载设置并清理空字符
        self.settings = {
            'ai_mode': str(self.db.get_setting('gomoku_ai_mode', 'simple')).replace('\0', ''),
            'api_key': str(self.db.get_setting('gomoku_api_key', '')).replace('\0', ''),
            'api_base': DOUBAO_API_BASE,  # 固定为豆包API地址
            'api_model': str(self.db.get_setting('gomoku_api_model', '您的推理接入点ID')).replace('\0', ''),
        }
    
    def _save_settings(self):
        """保存设置到数据库"""
        # 保存前清理空字符
        self.db.set_setting('gomoku_ai_mode', str(self.settings['ai_mode']).replace('\0', ''))
        self.db.set_setting('gomoku_api_key', str(self.settings['api_key']).replace('\0', ''))
        self.db.set_setting('gomoku_api_base', str(self.settings['api_base']).replace('\0', ''))
        self.db.set_setting('gomoku_api_model', str(self.settings['api_model']).replace('\0', ''))
    
    def _create_ui_elements(self):
        """创建UI元素"""
        center_x = self.width // 2
        start_y = 150
        
        # AI模式选择按钮
        self.ai_mode_buttons = []
        modes = [
            ('simple', '简单AI', '本地规则AI，免费快速'),
            ('llm', '豆包AI', '使用字节跳动豆包大模型')
        ]
        
        for i, (mode, name, desc) in enumerate(modes):
            x = center_x - 250 + i * 280
            y = start_y
            btn = {
                'mode': mode,
                'name': name,
                'desc': desc,
                'rect': pygame.Rect(x, y, 240, 80),
                'hovered': False
            }
            self.ai_mode_buttons.append(btn)
        
        # API配置区域
        self.api_config_y = start_y + 120
        
        # 输入框（简化为只有2个字段）
        self.input_fields = {
            'api_key': pygame.Rect(center_x - 300, self.api_config_y + 130, 600, 45),
            'api_model': pygame.Rect(center_x - 300, self.api_config_y + 230, 600, 45),
        }
        
        # 保存按钮
        self.save_button = pygame.Rect(center_x - 100, self.height - 120, 200, 50)
        self.save_button_hovered = False
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if event.type == pygame.MOUSEMOTION:
            mouse_pos = event.pos
            
            # 检查AI模式按钮悬停
            for btn in self.ai_mode_buttons:
                btn['hovered'] = btn['rect'].collidepoint(mouse_pos)
            
            # 检查保存按钮悬停
            self.save_button_hovered = self.save_button.collidepoint(mouse_pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            
            # AI模式选择
            for btn in self.ai_mode_buttons:
                if btn['rect'].collidepoint(mouse_pos):
                    self.settings['ai_mode'] = btn['mode']
                    self.message = f"已选择: {btn['name']}"
                    self.message_color = self.colors['success']
                    return
            
            # 输入框选择
            field_clicked = False
            if self.settings['ai_mode'] == 'llm':
                for field_name, rect in self.input_fields.items():
                    if rect.collidepoint(mouse_pos):
                        self.selected_field = field_name
                        self.input_text = self.settings[field_name]
                        field_label = '推理接入点ID' if field_name == 'api_model' else 'API密钥'
                        self.message = f"✓ 正在编辑: {field_label}，按Enter确认，ESC取消"
                        self.message_color = self.colors['accent']
                        field_clicked = True
                        return
            
            # 保存按钮
            if self.save_button.collidepoint(mouse_pos):
                self._save_and_apply_settings()
                return
            
            # 点击其他地方取消选择
            if not field_clicked:
                if self.selected_field:
                    self.message = "已取消编辑"
                    self.message_color = self.colors['text_dim']
                self.selected_field = None
        
        elif event.type == pygame.KEYDOWN:
            if self.selected_field:
                if event.key == pygame.K_RETURN:
                    # 确认输入（清理空字符）
                    cleaned_text = self.input_text.replace('\0', '').strip()
                    self.settings[self.selected_field] = cleaned_text
                    self.message = f"✓ {self.selected_field} 已更新！记得点击【保存并应用】"
                    self.message_color = self.colors['success']
                    self.selected_field = None
                elif event.key == pygame.K_ESCAPE:
                    # 取消输入
                    self.input_text = ""
                    self.message = "已取消编辑"
                    self.message_color = self.colors['text_dim']
                    self.selected_field = None
                elif event.key == pygame.K_BACKSPACE:
                    # 删除字符
                    self.input_text = self.input_text[:-1]
                elif event.key == pygame.K_v and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    # 粘贴（Ctrl+V）- 使用pygame内置剪贴板
                    try:
                        # 确保剪贴板已初始化
                        if not pygame.scrap.get_init():
                            pygame.scrap.init()
                            pygame.scrap.set_mode(pygame.SCRAP_CLIPBOARD)
                        
                        # 获取剪贴板文本
                        clipboard_data = pygame.scrap.get(pygame.SCRAP_TEXT)
                        if clipboard_data:
                            # 尝试多种编码解码
                            pasted_text = None
                            for encoding in ['utf-8', 'gbk', 'latin-1']:
                                try:
                                    pasted_text = clipboard_data.decode(encoding, errors='ignore').strip()
                                    if pasted_text:
                                        break
                                except:
                                    continue
                            
                            if pasted_text:
                                # 清理空字符和其他不可见控制字符
                                pasted_text = pasted_text.replace('\0', '')  # 移除空字符
                                pasted_text = ''.join(char for char in pasted_text if char.isprintable() or char in '\n\r\t')
                                pasted_text = pasted_text.strip()
                                
                                if pasted_text:
                                    self.input_text += pasted_text
                                    self.message = f"✓ 已粘贴（{len(pasted_text)}字符）"
                                    self.message_color = self.colors['success']
                                    print(f"✓ 粘贴成功: {pasted_text[:50]}...")
                                else:
                                    self.message = "⚠ 粘贴内容为空或包含非法字符"
                                    self.message_color = self.colors['warning']
                            else:
                                self.message = "⚠ 剪贴板内容无法解析"
                                self.message_color = self.colors['warning']
                        else:
                            self.message = "⚠ 剪贴板为空，请先复制内容"
                            self.message_color = self.colors['warning']
                    except Exception as e:
                        print(f"❌ 粘贴失败: {e}")
                        import traceback
                        traceback.print_exc()
                        self.message = "⚠ 粘贴失败，请手动输入"
                        self.message_color = self.colors['warning']
                else:
                    # 添加字符（支持所有可打印字符）
                    if event.unicode:
                        self.input_text += event.unicode
            elif event.key == pygame.K_ESCAPE:
                # 未选中输入框时，ESC退出设置菜单
                self.running = False
    
    def _save_and_apply_settings(self):
        """保存并应用设置"""
        # 验证设置
        if self.settings['ai_mode'] == 'llm':
            if not self.settings['api_key']:
                self.message = "❌ 错误：请输入豆包API密钥"
                self.message_color = self.colors['warning']
                return
            if not self.settings['api_model'] or self.settings['api_model'] == '您的推理接入点ID':
                self.message = "❌ 错误：请输入推理接入点ID"
                self.message_color = self.colors['warning']
                return
        
        # 保存到数据库
        self._save_settings()
        
        # 应用到ai_config
        try:
            import sys
            import os
            # 添加games目录到路径
            games_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'games')
            if games_path not in sys.path:
                sys.path.insert(0, games_path)
            
            from gomoku import ai_config
            # 应用设置，清理空字符
            ai_config.AI_CONFIG['mode'] = str(self.settings['ai_mode']).replace('\0', '')
            ai_config.AI_CONFIG['openai']['api_key'] = str(self.settings['api_key']).replace('\0', '')
            ai_config.AI_CONFIG['openai']['base_url'] = str(self.settings['api_base']).replace('\0', '')
            ai_config.AI_CONFIG['openai']['model'] = str(self.settings['api_model']).replace('\0', '')
            
            self.message = "✓ 豆包AI设置已保存并应用！"
            self.message_color = self.colors['success']
        except Exception as e:
            print(f"❌ 应用设置失败: {e}")
            import traceback
            traceback.print_exc()
            self.message = f"保存成功，应用失败: {str(e)}"
            self.message_color = self.colors['warning']
    
    def draw(self):
        """绘制设置菜单"""
        # 背景
        self.screen.fill(self.colors['background'])
        
        # 标题
        title = self.font_title.render("游戏设置 - 五子棋AI配置", True, self.colors['text'])
        title_rect = title.get_rect(center=(self.width // 2, 60))
        self.screen.blit(title, title_rect)
        
        # AI模式选择
        mode_label = self.font_large.render("AI模式选择", True, self.colors['text'])
        self.screen.blit(mode_label, (self.width // 2 - 300, 120))
        
        # 绘制AI模式按钮
        for btn in self.ai_mode_buttons:
            is_selected = self.settings['ai_mode'] == btn['mode']
            color = self.colors['accent'] if is_selected else (
                self.colors['panel_hover'] if btn['hovered'] else self.colors['panel']
            )
            
            # 按钮背景
            pygame.draw.rect(self.screen, color, btn['rect'], border_radius=8)
            if is_selected:
                pygame.draw.rect(self.screen, self.colors['accent'], btn['rect'], width=3, border_radius=8)
            else:
                pygame.draw.rect(self.screen, self.colors['border'], btn['rect'], width=2, border_radius=8)
            
            # 按钮文字
            name_text = self.font_large.render(btn['name'], True, self.colors['text'])
            name_rect = name_text.get_rect(center=(btn['rect'].centerx, btn['rect'].centery - 12))
            self.screen.blit(name_text, name_rect)
            
            desc_text = self.font_small.render(btn['desc'], True, self.colors['text_dim'])
            desc_rect = desc_text.get_rect(center=(btn['rect'].centerx, btn['rect'].centery + 15))
            self.screen.blit(desc_text, desc_rect)
        
        # 大模型AI配置区域（仅在选择LLM时显示）
        if self.settings['ai_mode'] == 'llm':
            self._draw_llm_config()
        
        # 消息提示
        if self.message:
            # 过滤空字符以防渲染错误
            safe_message = self.message.replace('\0', '')
            msg = self.font_medium.render(safe_message, True, self.message_color)
            msg_rect = msg.get_rect(center=(self.width // 2, self.height - 180))
            self.screen.blit(msg, msg_rect)
        
        # 保存按钮
        btn_color = self.colors['accent'] if self.save_button_hovered else self.colors['panel']
        pygame.draw.rect(self.screen, btn_color, self.save_button, border_radius=8)
        pygame.draw.rect(self.screen, self.colors['border'], self.save_button, width=2, border_radius=8)
        
        save_text = self.font_large.render("保存并应用", True, self.colors['text'])
        save_rect = save_text.get_rect(center=self.save_button.center)
        self.screen.blit(save_text, save_rect)
        
        # 提示
        hint = self.font_small.render("按 ESC 返回游戏", True, self.colors['text_dim'])
        hint_rect = hint.get_rect(center=(self.width // 2, self.height - 40))
        self.screen.blit(hint, hint_rect)
    
    def _draw_llm_config(self):
        """绘制豆包AI配置区域"""
        y = self.api_config_y
        
        # 标题
        title = self.font_large.render("豆包AI配置 (字节跳动)", True, self.colors['text'])
        self.screen.blit(title, (self.width // 2 - 300, y))
        
        # 使用说明
        hint1 = self.font_small.render("💡 点击输入框编辑，Enter确认，Ctrl+V粘贴", True, self.colors['accent'])
        self.screen.blit(hint1, (self.width // 2 - 300, y + 30))
        
        hint2 = self.font_small.render("⚠️  必须填写推理接入点ID，不是模型名称！", True, self.colors['warning'])
        self.screen.blit(hint2, (self.width // 2 - 300, y + 52))
        
        # API地址说明（固定）
        api_label = self.font_medium.render("API地址（固定）:", True, self.colors['text_dim'])
        self.screen.blit(api_label, (self.width // 2 - 300, y + 85))
        api_value = self.font_medium.render(self.settings['api_base'], True, self.colors['text_dim'])
        self.screen.blit(api_value, (self.width // 2 - 120, y + 85))
        
        # 输入框（只有API密钥和推理接入点ID）
        fields = [
            ('api_key', 'API密钥 (ARK_API_KEY)', '点击输入豆包API密钥'),
            ('api_model', '推理接入点ID ⚠️', '例如: doubao-seed-1-6-lite-251015'),
        ]
        
        for i, (field_name, label, placeholder) in enumerate(fields):
            y_pos = y + 130 + i * 100
            
            # 标签
            label_text = self.font_medium.render(label + ":", True, self.colors['text'])
            self.screen.blit(label_text, (self.width // 2 - 300, y_pos - 28))
            
            # 输入框
            rect = self.input_fields[field_name]
            is_selected = self.selected_field == field_name
            is_hovered = rect.collidepoint(pygame.mouse.get_pos())
            
            # 根据状态选择颜色和边框
            if is_selected:
                bg_color = self.colors['panel']
                border_color = self.colors['accent']
                border_width = 3
            elif is_hovered:
                bg_color = self.colors['panel_hover']
                border_color = self.colors['accent']
                border_width = 2
            else:
                bg_color = self.colors['panel']
                border_color = self.colors['border']
                border_width = 2
            
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=8)
            pygame.draw.rect(self.screen, border_color, rect, width=border_width, border_radius=8)
            
            # 显示内容（正在编辑时显示input_text，否则显示保存的值）
            if is_selected:
                # 正在编辑：显示输入的文本
                display_text = self.input_text.replace('\0', '')  # 过滤空字符
                text_color = self.colors['text']
                # API密钥部分隐藏（但编辑时显示完整内容）
                if field_name == 'api_key' and len(display_text) > 10:
                    display_text = display_text[:10] + '*' * (len(display_text) - 10)
            else:
                # 未编辑：显示已保存的值或placeholder
                saved_value = str(self.settings[field_name]).replace('\0', '')
                if saved_value and saved_value != '您的推理接入点ID':
                    display_text = saved_value
                    text_color = self.colors['text']
                    # API密钥部分隐藏
                    if field_name == 'api_key' and len(display_text) > 10:
                        display_text = display_text[:10] + '***'
                else:
                    # 显示placeholder提示
                    display_text = placeholder
                    text_color = self.colors['text_dim']
            
            text = self.font_medium.render(display_text, True, text_color)
            text_rect = text.get_rect(midleft=(rect.x + 15, rect.centery))
            
            # 裁剪文本以适应输入框
            if text_rect.width > rect.width - 30:
                # 从右边开始显示
                visible_text = display_text
                while text_rect.width > rect.width - 30 and len(visible_text) > 0:
                    visible_text = visible_text[1:]
                    text = self.font_medium.render(visible_text, True, text_color)
                    text_rect = text.get_rect(midleft=(rect.x + 15, rect.centery))
            
            self.screen.blit(text, text_rect)
            
            # 光标
            if is_selected:
                cursor_x = text_rect.right + 2
                pygame.draw.line(
                    self.screen,
                    self.colors['text'],
                    (cursor_x, rect.y + 10),
                    (cursor_x, rect.bottom - 10),
                    2
                )
    
    def run(self) -> bool:
        """
        运行设置菜单
        
        Returns:
            是否保存了设置
        """
        self.running = True
        clock = pygame.time.Clock()
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE and not self.selected_field:
                        self.running = False
                        return False
                
                self.handle_event(event)
            
            self.draw()
            pygame.display.flip()
            clock.tick(60)
        
        return False

