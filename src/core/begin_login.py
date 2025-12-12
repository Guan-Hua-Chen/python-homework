import pygame
import os
import sys
import re
from core.game import game
from core.loading import LoadingScreen
from core.lazy_frame_animation import LazyFrameAnimation

class LoginScreen:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        # 设置标题
        pygame.display.set_caption("Hello Genshin!")

        self.WINDOW_SIZE = (1000, 800)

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

        # 懒加载帧动画
        self.frame_animation = LazyFrameAnimation(
            folder=self.FRAME_PATH,
            window_size=self.WINDOW_SIZE,
            fps=30,
            max_cache=40
        )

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
                    # 当鼠标触碰到“开始游戏”或“历史记录”时变成可点击状态
                    if rect1.collidepoint(mouse_pos):
                        self.click_sound.play()
                        # 恢复系统鼠标可见
                        pygame.mouse.set_visible(True)
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                        # 暂停主BGM
                        pygame.mixer.music.pause()
                        # 加载并且运行过渡动画窗口
                        loading = LoadingScreen(self.screen, self.WINDOW_SIZE)
                        loading.show_progress_bar()
                        # 加载并且运行游戏窗口
                        play_game = game()
                        play_game.start_game()

                        pygame.quit()
                        sys.exit()
                # 判断鼠标是否进入或离开窗口
                elif event.type == pygame.WINDOWENTER:
                    mouse_in_window = True
                    pygame.mouse.set_visible(False)  # 隐藏系统鼠标
                elif event.type == pygame.WINDOWLEAVE:
                    mouse_in_window = False
                    pygame.mouse.set_visible(True)  # 显示系统鼠标

            # 帧动画播放
            self.frame_animation.update()
            self.frame_animation.draw(self.screen)

            # 原神图标
            icon_rect = self.genshin_icon.get_rect()
            icon_rect.midtop = (self.WINDOW_SIZE[0] // 2, 0)
            self.screen.blit(self.genshin_icon, icon_rect)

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

            hovered_now = rect1.collidepoint(mouse_pos) or rect2.collidepoint(mouse_pos)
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
