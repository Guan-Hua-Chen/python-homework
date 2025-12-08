import pygame
import os
import sys
from core.game import game
from core.loading import LoadingScreen

class LoginScreen:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        # 设置标题
        pygame.display.set_caption("Hello Genshin!")

        self.WINDOW_SIZE = (1000, 800)
        # 获取src目录
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # 帧动画资源路径
        self.FRAME_PATH = os.path.join(self.BASE_DIR, "assets", "Genshin_Frame")
        # 音频文件路径
        self.MUSIC_PATH = os.path.join(self.BASE_DIR,"assets","music","HOYO-MiX-GenshinImpactMainTheme.flac")

        # 加载点击音效
        self.CLICK_SOUND_PATH = os.path.join(self.BASE_DIR, "assets", "music", "Genshin Impact [DoorThrough].mp3")
        self.click_sound = pygame.mixer.Sound(self.CLICK_SOUND_PATH)

        # 加载触碰音效
        self.TOUCH_SOUND_PATH = os.path.join(self.BASE_DIR, "assets", "music", "Genshin Impact [Duang].mp3")
        self.touch_sound = pygame.mixer.Sound(self.TOUCH_SOUND_PATH)

        # 加载原神图标
        self.GENSHEN_ICON_PATH = os.path.join(self.BASE_DIR, "assets", "images", "png","Genshin.png")
        self.genshin_icon = pygame.image.load(self.GENSHEN_ICON_PATH)
        self.genshin_icon = pygame.transform.smoothscale(self.genshin_icon, (100, 100))

        # BGM 循环播放
        pygame.mixer.music.load(self.MUSIC_PATH)
        pygame.mixer.music.play(-1)

        # 加载帧动画图片列表
        self.frames = []
        for fname in sorted(os.listdir(self.FRAME_PATH)):
            if fname.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                img = pygame.image.load(os.path.join(self.FRAME_PATH, fname))
                img = pygame.transform.scale(img, self.WINDOW_SIZE)
                self.frames.append(img)
        self.frame_index = 0
        self.frame_timer = 0
        self.frame_interval = 100  # 每帧间隔毫秒，可调整

        # 设置窗口大小
        self.screen = pygame.display.set_mode(self.WINDOW_SIZE)
        if self.frames:
            self.screen.blit(self.frames[0], (0, 0))
         # 在窗口上方中央显示原神图标
        icon_rect = self.genshin_icon.get_rect()
        icon_rect.midtop = (self.WINDOW_SIZE[0] // 2, 0)
        self.screen.blit(self.genshin_icon, icon_rect)

        # 绘制矩形来当按钮
        self.rect_begin_color = (100,121,164)
        self.rect_begin_pos = (700, 400, 200, 50)
        pygame.draw.rect(self.screen, self.rect_begin_color, self.rect_begin_pos, 0)

        self.rect_history_color = (100,121,164)
        self.rect_history_pos = (700, 500, 200, 50)
        pygame.draw.rect(self.screen, self.rect_history_color, self.rect_history_pos, 0)

        # 添加文字并且居中 -- 开始游戏
        font = pygame.font.SysFont("SimHei", 20)
        text_surface = font.render("开始游戏", True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.rect_begin_pos[0] + self.rect_begin_pos[2] // 2, self.rect_begin_pos[1] + self.rect_begin_pos[3] // 2))
        self.screen.blit(text_surface, text_rect)

        # 添加文字并且居中 -- 历史记录
        text_surface = font.render("历史记录", True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.rect_history_pos[0] + self.rect_history_pos[2] // 2, self.rect_history_pos[1] + self.rect_history_pos[3] // 2))
        self.screen.blit(text_surface, text_rect)

        # 将上述的绘制内容在窗口中
        pygame.display.flip()

    def run(self):
        hovered_last = False
        clock = pygame.time.Clock()
        while True:
            # 按键事件的处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    rect1 = pygame.Rect(self.rect_begin_pos)
                    if rect1.collidepoint(mouse_pos):
                        self.click_sound.play()
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                        pygame.mixer.music.pause()
                        loading = LoadingScreen(self.screen, self.WINDOW_SIZE)
                        loading.show_progress_bar()
                        play_game = game()
                        play_game.start_game()
                        pygame.quit()
                        sys.exit()
            # 帧动画播放
            if self.frames:
                self.frame_timer += clock.get_time()
                if self.frame_timer >= self.frame_interval:
                    self.frame_index = (self.frame_index + 1) % len(self.frames)
                    self.frame_timer = 0
                self.screen.blit(self.frames[self.frame_index], (0, 0))
                # 重新绘制图标和按钮并且每帧进行刷新
                icon_rect = self.genshin_icon.get_rect()
                icon_rect.midtop = (self.WINDOW_SIZE[0] // 2, 0)
                self.screen.blit(self.genshin_icon, icon_rect)
                pygame.draw.rect(self.screen, self.rect_begin_color, self.rect_begin_pos, 0)
                pygame.draw.rect(self.screen, self.rect_history_color, self.rect_history_pos, 0)
                font = pygame.font.SysFont("SimHei", 20)
                text_surface = font.render("开始游戏", True, (255, 255, 255))
                text_rect = text_surface.get_rect(center=(self.rect_begin_pos[0] + self.rect_begin_pos[2] // 2, self.rect_begin_pos[1] + self.rect_begin_pos[3] // 2))
                self.screen.blit(text_surface, text_rect)
                text_surface = font.render("历史记录", True, (255, 255, 255))
                text_rect = text_surface.get_rect(center=(self.rect_history_pos[0] + self.rect_history_pos[2] // 2, self.rect_history_pos[1] + self.rect_history_pos[3] // 2))
                self.screen.blit(text_surface, text_rect)
                pygame.display.flip()
            # 鼠标移动到“开始游戏”和“历史记录”的时候鼠标改变状态
            mouse_pos = pygame.mouse.get_pos()
            rect1 = pygame.Rect(self.rect_begin_pos)
            rect2 = pygame.Rect(self.rect_history_pos)
            hovered_now = rect1.collidepoint(mouse_pos) or rect2.collidepoint(mouse_pos)
            # 让触碰音效是响一次
            if hovered_now:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if not hovered_last:
                    self.touch_sound.play()
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            hovered_last = hovered_now
            clock.tick(60)  # 控制帧率