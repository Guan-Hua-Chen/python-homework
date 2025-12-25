import pygame
import os
import sys
import re
import webbrowser
import time
import threading
from core.game import Game
from core.loading import LoadingScreen
from core.lazy_frame_animation import LazyFrameAnimation
from core.history_log import HistoryLog
from .auto_genshin import find_and_click

class LoginScreen:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        # 设置标题
        pygame.display.set_caption("Hello Genshin!")

        self.WINDOW_SIZE = (1000, 800)

        self.URL = 'https://www.yuanshen.com/#/'

        # 获取 src 目录
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 资源路径
        self.FRAME_PATH = os.path.join(self.BASE_DIR, "assets", "Genshin_Frame")
        self.MUSIC_PATH = os.path.join(self.BASE_DIR, "assets", "music", "HOYO-MiX-GenshinImpactMainTheme.flac")

        self.CLICK_SOUND_PATH = os.path.join(self.BASE_DIR, "assets", "music", "Genshin Impact [DoorThrough].mp3")
        self.TOUCH_SOUND_PATH = os.path.join(self.BASE_DIR, "assets", "music", "Genshin Impact [Duang].mp3")

        # 音效
        self.click_sound = pygame.mixer.Sound(self.CLICK_SOUND_PATH)
        self.touch_sound = pygame.mixer.Sound(self.TOUCH_SOUND_PATH)

        # 原神图标
        self.GENSHEN_ICON_PATH = os.path.join(self.BASE_DIR, "assets", "images", "png", "Genshin.png")
        self.genshin_icon = pygame.image.load(self.GENSHEN_ICON_PATH)
        self.genshin_icon = pygame.transform.smoothscale(self.genshin_icon, (100, 100))

        # 加载鼠标图片
        self.cursor_path = os.path.join(self.BASE_DIR, "assets", "images", "png", "T_Mouse.png")
        if os.path.exists(self.cursor_path):
            self.cursor_img = pygame.image.load(self.cursor_path)
        else:
            self.cursor_img = None
        
        # 神奇按钮
        self.CLICK_ME_PATH = os.path.join(self.BASE_DIR, "assets", "images", "png", "ClickMe.png")
        self.click_me_icon = pygame.image.load(self.CLICK_ME_PATH)



        # 判断Genshin_Frame文件夹是否存在
        if os.path.exists(self.FRAME_PATH) and os.path.isdir(self.FRAME_PATH):
            self.has_frame_animation = True
            self.frame_animation = LazyFrameAnimation(
                folder=self.FRAME_PATH,
                window_size=self.WINDOW_SIZE,
                fps=30,
                max_cache=40
            )
        else:
            self.has_frame_animation = False
            # 加载背景图
            self.BG_IMG_PATH = os.path.join(self.BASE_DIR, "assets", "images", "png", "Genshin_0.png")
            self.bg_img = pygame.image.load(self.BG_IMG_PATH)
            self.bg_img = pygame.transform.smoothscale(self.bg_img, self.WINDOW_SIZE)

        # 设置窗口
        self.screen = pygame.display.set_mode(self.WINDOW_SIZE)
        # 加载自定义鼠标图片的像素格式
        if self.cursor_img is not None:
            self.cursor_img = self.cursor_img.convert_alpha()

        # BGM
        pygame.mixer.music.load(self.MUSIC_PATH)
        pygame.mixer.music.play(-1)

        # 开始游戏
        self.rect_begin_color = (100, 121, 164)
        self.rect_begin_pos = (700, 400, 200, 50)
        # 历史记录
        self.rect_history_color = (100, 121, 164)
        self.rect_history_pos = (700, 500, 200, 50)

    def run(self):
        hovered_last = False
        clock = pygame.time.Clock()
        mouse_in_window = False

        while True:
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                # 处理鼠标左键点击事件
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    rect1 = pygame.Rect(self.rect_begin_pos)
                    rect2 = pygame.Rect(self.rect_history_pos)  # 历史记录按钮矩形
                    # 神奇按钮
                    button_rect = self.click_me_icon.get_rect()
                    button_rect.bottomright = (self.WINDOW_SIZE[0] - 20, self.WINDOW_SIZE[1] - 20)
                    if button_rect.collidepoint(mouse_pos):
                        webbrowser.open(self.URL)
                        time.sleep(1)
                        threading.Thread(target=find_and_click,
                        kwargs={"confidence": 0.8,
                        "interval": 0.5,
                        "timeout": 30
                        },
                        daemon=True
                        ).start()
                    # 当鼠标触碰到"开始游戏"或"历史记录"时变成可点击状态
                    if rect1.collidepoint(mouse_pos):
                        # 显示模式选择界面
                        self.show_mode_selection()
                    # 点击历史记录按钮
                    elif rect2.collidepoint(mouse_pos):
                        # 恢复系统鼠标可见
                        pygame.mouse.set_visible(True)
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                        # 暂停主BGM
                        pygame.mixer.music.pause()
                        # 加载并运行历史记录界面
                        history_log = HistoryLog()
                        history_log.run()
                        
                        pygame.quit()
                        sys.exit()
                # 判断鼠标是否进入或离开窗口
                elif event.type == pygame.WINDOWENTER:
                    mouse_in_window = True
                    pygame.mouse.set_visible(False)  # 隐藏系统鼠标
                elif event.type == pygame.WINDOWLEAVE:
                    mouse_in_window = False
                    pygame.mouse.set_visible(True)  # 显示系统鼠标


            # 帧动画或背景图
            if self.has_frame_animation:
                self.frame_animation.update()
                self.frame_animation.draw(self.screen)
            else:
                self.screen.blit(self.bg_img, (0, 0))

            # 原神图标
            icon_rect = self.genshin_icon.get_rect()
            icon_rect.midtop = (self.WINDOW_SIZE[0] // 2, 0)
            self.screen.blit(self.genshin_icon, icon_rect)

            # 神奇按钮
            button_rect = self.click_me_icon.get_rect()
            button_rect.bottomright = (self.WINDOW_SIZE[0] - 20, self.WINDOW_SIZE[1] - 20)
            mouse_pos = pygame.mouse.get_pos()
            if button_rect.collidepoint(mouse_pos):
                # 放大
                scale = 1.15
                new_size = (int(button_rect.width * scale), int(button_rect.height * scale))
                scaled_icon = pygame.transform.smoothscale(self.click_me_icon, new_size)
                # 让放大后中心点和原来一致
                scaled_rect = scaled_icon.get_rect()
                scaled_rect.center = button_rect.center
                self.screen.blit(scaled_icon, scaled_rect)
            else:
                self.screen.blit(self.click_me_icon, button_rect)

            # 按钮绘制
            pygame.draw.rect(self.screen, self.rect_begin_color, self.rect_begin_pos, 0)
            pygame.draw.rect(self.screen, self.rect_history_color, self.rect_history_pos, 0)

            # 设置字体
            font = pygame.font.SysFont("SimHei", 20)

            text_surface = font.render("开始游戏", True, (255, 255, 255))
            # 居中显示
            text_rect = text_surface.get_rect(center=(
                self.rect_begin_pos[0] + self.rect_begin_pos[2] // 2,
                self.rect_begin_pos[1] + self.rect_begin_pos[3] // 2
            ))
            self.screen.blit(text_surface, text_rect)

            text_surface = font.render("历史记录", True, (255, 255, 255))
            # 居中显示
            text_rect = text_surface.get_rect(center=(
                self.rect_history_pos[0] + self.rect_history_pos[2] // 2,
                self.rect_history_pos[1] + self.rect_history_pos[3] // 2
            ))
            self.screen.blit(text_surface, text_rect)

            # 如果鼠标在窗口内，则绘制自定义鼠标
            if mouse_in_window and self.cursor_img is not None:
                x, y = pygame.mouse.get_pos()
                self.screen.blit(self.cursor_img, (x, y))

            # 刷新绘制
            pygame.display.flip()

            # 鼠标悬停音效
            mouse_pos = pygame.mouse.get_pos()
            rect1 = pygame.Rect(self.rect_begin_pos)
            rect2 = pygame.Rect(self.rect_history_pos)

            hovered_now = rect1.collidepoint(mouse_pos) or rect2.collidepoint(mouse_pos) or button_rect.collidepoint(mouse_pos)
            #让鼠标触碰的音效只响一次
            if hovered_now:
                if not mouse_in_window:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if not hovered_last:
                    self.touch_sound.play()
            else:
                if not mouse_in_window:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

            hovered_last = hovered_now
            clock.tick(60) # 控制主帧率
            
    def show_mode_selection(self):
        # 显示模式选择界面
        clock = pygame.time.Clock()
        mode_selected = None
        
        # 模式按钮位置
        single_rect = pygame.Rect(300, 350, 150, 60)
        double_rect = pygame.Rect(550, 350, 150, 60)
        back_rect = pygame.Rect(425, 450, 150, 60)
        
        while mode_selected is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    if single_rect.collidepoint(mouse_pos):
                        self.click_sound.play()  # 播放点击音效
                        mode_selected = "single"
                    elif double_rect.collidepoint(mouse_pos):
                        self.click_sound.play()  # 播放点击音效
                        mode_selected = "double"
                    elif back_rect.collidepoint(mouse_pos):
                        return  # 返回到主菜单，不开始游戏

            # 绘制背景
            if self.has_frame_animation:
                self.frame_animation.update()
                self.frame_animation.draw(self.screen)
            else:
                self.screen.blit(self.bg_img, (0, 0))

            # 原神图标
            icon_rect = self.genshin_icon.get_rect()
            icon_rect.midtop = (self.WINDOW_SIZE[0] // 2, 0)
            self.screen.blit(self.genshin_icon, icon_rect)

            # 模式选择标题
            title_font = pygame.font.SysFont("SimHei", 40)
            title_surface = title_font.render("选择游戏模式", True, (255, 255, 255))
            title_rect = title_surface.get_rect(center=(self.WINDOW_SIZE[0] // 2, 250))
            self.screen.blit(title_surface, title_rect)

            # 单人模式按钮
            pygame.draw.rect(self.screen, (100, 121, 164), single_rect, 0, border_radius=10)
            mouse_pos = pygame.mouse.get_pos()
            if single_rect.collidepoint(mouse_pos):
                pygame.draw.rect(self.screen, (120, 141, 184), single_rect, 0, border_radius=10)
            else:
                pygame.draw.rect(self.screen, (100, 121, 164), single_rect, 0, border_radius=10)
            
            font = pygame.font.SysFont("SimHei", 24)
            text_surface = font.render("单人模式", True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=single_rect.center)
            self.screen.blit(text_surface, text_rect)

            # 双人模式按钮
            pygame.draw.rect(self.screen, (100, 121, 164), double_rect, 0, border_radius=10)
            if double_rect.collidepoint(mouse_pos):
                pygame.draw.rect(self.screen, (120, 141, 184), double_rect, 0, border_radius=10)
            else:
                pygame.draw.rect(self.screen, (100, 121, 164), double_rect, 0, border_radius=10)
            
            text_surface = font.render("双人模式", True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=double_rect.center)
            self.screen.blit(text_surface, text_rect)

            # 返回按钮
            pygame.draw.rect(self.screen, (220, 80, 60), back_rect, 0, border_radius=10)
            if back_rect.collidepoint(mouse_pos):
                pygame.draw.rect(self.screen, (240, 100, 80), back_rect, 0, border_radius=10)
            else:
                pygame.draw.rect(self.screen, (220, 80, 60), back_rect, 0, border_radius=10)
            
            text_surface = font.render("返回", True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=back_rect.center)
            self.screen.blit(text_surface, text_rect)

            # 绘制自定义鼠标（保持鼠标可见）
            if self.cursor_img is not None:
                x, y = pygame.mouse.get_pos()
                self.screen.blit(self.cursor_img, (x, y))

            pygame.display.flip()
            clock.tick(60)

        # 如果选择了模式，开始游戏
        if mode_selected:
            # 恢复系统鼠标可见
            pygame.mouse.set_visible(True)
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            # 暂停主BGM
            pygame.mixer.music.pause()
            # 加载并且运行过渡动画窗口
            loading = LoadingScreen(self.screen, self.WINDOW_SIZE)
            loading.show_progress_bar()
            # 加载并且运行游戏窗口
            play_game = Game(mode=mode_selected)
            play_game.run()
