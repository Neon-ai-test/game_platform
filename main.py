"""
游戏平台主程序

整合所有模块，提供统一的游戏平台入口。
"""

import pygame
import sys
import os
from game_platform.core.database import Database
from game_platform.core.config import Config
from game_platform.core.game_manager import GameManager
from game_platform.ui.main_menu import MainMenu


class GamePlatform:
    """
    游戏平台主类
    
    负责平台初始化、主循环和游戏管理。
    """
    
    def __init__(self):
        """初始化游戏平台"""
        print("=" * 50)
        print("游戏平台启动中...")
        print("=" * 50)
        
        # 初始化pygame
        pygame.init()
        pygame.mixer.init()
        
        # 初始化数据库
        self.db = Database()
        self.db.init_database()
        print("✓ 数据库初始化完成")
        
        # 初始化配置
        self.config = Config(self.db)
        print("✓ 配置加载完成")
        
        # 创建窗口
        self._create_window()
        
        # 初始化游戏管理器
        self.game_manager = GameManager()
        game_count = self.game_manager.discover_games()
        print(f"✓ 发现 {game_count} 个游戏")
        
        # 创建主菜单
        self.main_menu = MainMenu(self.screen, self.game_manager)
        
        self.running = True
        
        print("=" * 50)
        print("游戏平台启动完成！")
        print("=" * 50)
        print()
    
    def _create_window(self):
        """创建游戏窗口"""
        # 获取窗口配置
        width = self.config.window_width
        height = self.config.window_height
        
        # 创建窗口
        flags = pygame.RESIZABLE
        
        if self.config.window_maximized:
            flags |= pygame.FULLSCREEN
        
        self.screen = pygame.display.set_mode((width, height), flags)
        pygame.display.set_caption("游戏平台")
        
        # 设置窗口图标（如果存在）
        icon_path = "platform/assets/images/icon.png"
        if os.path.exists(icon_path):
            try:
                icon = pygame.image.load(icon_path)
                pygame.display.set_icon(icon)
            except:
                pass
        
        print(f"✓ 窗口创建完成 ({width}×{height})")
    
    def run(self):
        """运行游戏平台主循环"""
        try:
            while self.running:
                # 显示主菜单并获取选择的游戏
                selected_game_id = self.main_menu.run()
                
                if selected_game_id is None:
                    # 用户选择退出
                    self.running = False
                    break
                
                # 运行选中的游戏
                self._run_game(selected_game_id)
                
                # 游戏结束后重新创建主菜单（因为窗口可能被调整）
                self.main_menu = MainMenu(self.screen, self.game_manager)
        
        except Exception as e:
            print(f"\n错误: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.cleanup()
    
    def _run_game(self, game_id: str):
        """
        运行指定的游戏
        
        Args:
            game_id: 游戏ID
        """
        print(f"\n启动游戏: {game_id}")
        
        try:
            # 加载游戏类
            game_class = self.game_manager.load_game(game_id)
            
            if not game_class:
                print(f"错误: 无法加载游戏 {game_id}")
                return
            
            # 保存最后运行的游戏
            self.config.last_game = game_id
            
            # 创建游戏实例
            game_instance = game_class(self.screen, self.db)
            
            # 运行游戏
            game_instance.run(fps=self.config.fps)
            
            print(f"游戏 {game_id} 已退出")
        
        except Exception as e:
            print(f"运行游戏失败: {e}")
            import traceback
            traceback.print_exc()
            
            # 显示错误提示
            self._show_error(f"游戏运行错误: {str(e)}")
    
    def _show_error(self, message: str):
        """
        显示错误信息
        
        Args:
            message: 错误消息
        """
        font = pygame.font.Font(None, 32)
        
        # 显示3秒
        for _ in range(180):  # 3秒 * 60FPS
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
            
            self.screen.fill((50, 50, 50))
            
            # 绘制错误消息
            error_text = font.render("错误", True, (255, 100, 100))
            error_rect = error_text.get_rect(center=(self.screen.get_width() // 2, 200))
            self.screen.blit(error_text, error_rect)
            
            # 绘制详细信息
            detail_font = pygame.font.Font(None, 24)
            detail_text = detail_font.render(message, True, (255, 255, 255))
            detail_rect = detail_text.get_rect(center=(self.screen.get_width() // 2, 250))
            self.screen.blit(detail_text, detail_rect)
            
            pygame.display.flip()
            pygame.time.Clock().tick(60)
    
    def cleanup(self):
        """清理资源"""
        print("\n" + "=" * 50)
        print("清理资源...")
        
        # 保存配置
        current_size = self.screen.get_size()
        self.config.window_size = current_size
        
        # 关闭数据库
        self.db.close()
        print("✓ 数据库已关闭")
        
        # 退出pygame
        pygame.quit()
        print("✓ pygame已退出")
        
        print("游戏平台已关闭")
        print("=" * 50)


def main():
    """主函数"""
    try:
        # 创建并运行游戏平台
        platform = GamePlatform()
        platform.run()
    
    except KeyboardInterrupt:
        print("\n\n用户中断")
    
    except Exception as e:
        print(f"\n严重错误: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
    
    finally:
        sys.exit(0)


if __name__ == "__main__":
    main()

