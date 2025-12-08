import pygame
import time
import os
import time
import pygame

class LoadingScreen:
    def __init__(self, screen, window_size):
        self.screen = screen
        self.window_size = window_size

    def show(self, duration=2000):
        font = pygame.font.SysFont("SimHei", 30)
        start_time = pygame.time.get_ticks()
        dot_count = 0
        while pygame.time.get_ticks() - start_time < duration:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
            self.screen.fill((0, 0, 0))
            text = "正在进入游戏" + "." * (dot_count % 4)
            text_surface = font.render(text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(self.window_size[0] // 2, self.window_size[1] // 2))
            self.screen.blit(text_surface, text_rect)
            pygame.display.flip()
            dot_count += 1
            pygame.time.delay(300)

    def show_progress_bar(self):

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        img_path = os.path.join(base_dir, "assets", "images", "png", "Elements.png")

        screen_width, screen_height = self.window_size

        # 加载并缩放图片
        img = pygame.image.load(img_path).convert_alpha()
        img_width, img_height = img.get_size()
        img = pygame.transform.scale(img, (screen_width, img_height))

        # 底图（暗色）
        base_img = img.copy()
        base_img.set_alpha(80)

        # 高亮图
        glow_img = img.copy()

        progress = 0.0
        clock = pygame.time.Clock()
        running = True

        # 渐变宽度
        fade_width = 40

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

            # 模拟加载
            progress += 0.003
            progress = min(progress, 1.0)

            current_width = int(screen_width * progress)

            self.screen.fill((10, 10, 20))

            y = (screen_height - img_height) // 2

            # 画底图
            self.screen.blit(base_img, (0, y))

            #画高亮进度
            if current_width > 0:
                # 主体
                main_width = max(0, current_width - fade_width)
                if main_width > 0:
                    self.screen.blit(
                        glow_img,
                        (0, y),
                        (0, 0, main_width, img_height)
                    )

                # 渐变边缘
                fade_surf = pygame.Surface((fade_width, img_height), pygame.SRCALPHA)
                for i in range(fade_width):
                    alpha = int(255 * (i / fade_width))
                    fade_surf.blit(
                        glow_img,
                        (-i, 0),
                        (main_width + i, 0, 1, img_height)
                    )
                    fade_surf.set_alpha(alpha)

                self.screen.blit(fade_surf, (main_width, y))

            pygame.display.flip()
            clock.tick(60)

            if progress >= 1:
                time.sleep(0.8)
                running = False