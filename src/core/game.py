import pygame
import os
from PIL import Image, ImageSequence

#基类------鱼
class fish:
    def __init__(self,size):
        self.size = size



class player_fish(fish):
    def __init__(self):
        super().__init__(size = 1)
        self.score = 0
        self.blood = 5


class game:

    def __init__(self):
        # 初始化pygame
        pygame.init()
        self.screen_width = 1000
        self.screen_height = 800
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("游戏界面")

        # 初始化音频加载
        pygame.mixer.init()
        
        # 初始化时钟（控制帧率）
        self.clock = pygame.time.Clock()
        self.fps = 60  # 游戏帧率
        # 获取src目录
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 加载背景图（容错处理）
        self.bg_image = self.load_background()

        # 加载BGM并循环播放
        self.MUSIC_PATH = os.path.join(self.BASE_DIR, "assets", "music", "品茗尝清心.ogg")
        pygame.mixer.music.load(self.MUSIC_PATH)
        pygame.mixer.music.play(-1)

        # 预加载左右方向的鱼GIF帧和延迟
        self.fish_assets = {
            'left': self.load_gif_frames("myfish_left.gif"),
            'right': self.load_gif_frames("myfish_right.gif")
        }
        # 初始方向（默认向右）
        self.fish_direction = 'right'
        self.current_frames, self.current_delays = self.fish_assets[self.fish_direction]
        self.current_frame = 0  # 当前帧索引
        self.frame_timer = 0    # 帧计时器（累计时间）
        
        # 鱼的移动参数与初始位置
        self.move_speed = 5  # 移动速度（像素/帧）
        first_frame = self.current_frames[0]
        self.fish_width = first_frame.get_width()   # 鱼的宽度（从帧获取）
        self.fish_height = first_frame.get_height() # 鱼的高度（从帧获取）
        self.fish_x = self.screen_width // 2        # 初始x坐标（屏幕中央）
        self.fish_y = self.screen_height // 2       # 初始y坐标（屏幕中央）

        # 初始化玩家
        self.player1 = player_fish()

    def load_background(self):
        """加载背景图（容错处理）"""
        bg_path = os.path.join(self.BASE_DIR, "assets", "images", "jpg", "back_ground.jpg")
        try:
            bg = pygame.image.load(bg_path).convert()
            return pygame.transform.scale(bg, (self.screen_width, self.screen_height))
        except:
            # 背景图加载失败，用灰色纯色背景
            bg = pygame.Surface((self.screen_width, self.screen_height))
            bg.fill((200, 200, 200))
            return bg
        
    def draw_ui(self):
        """绘制UI元素（背景、展示方框、文字）"""
        # 绘制背景
        self.screen.blit(self.bg_image, (0, 0))
        
        # 绘制展示方框
        similar_color = (0, 73, 175)
        rect_score_pos = (0, 0, self.screen_width, 150)
        pygame.draw.rect(self.screen, similar_color, rect_score_pos)
        
        # 绘制文字（血量、总分、玩家提示）
        try:
            font = pygame.font.SysFont("SimHei", 20)
        except:
            font = pygame.font.Font(None, 20)
        text_color = (255, 255, 255)
        
        # 玩家提示
        player_text = font.render("玩家1", True, text_color)
        player_rect = player_text.get_rect(center=(100, 75))
        self.screen.blit(player_text, player_rect)
        
        # 血量文字
        blood_text = font.render(f"血量: {self.player1.blood}", True, text_color)
        blood_rect = blood_text.get_rect(center=(300, 75))
        self.screen.blit(blood_text, blood_rect)
        
        # 总分文字
        score_text = font.render(f"总分: {self.player1.score}", True, text_color)
        score_rect = score_text.get_rect(center=(500, 75))
        self.screen.blit(score_text, score_rect)

    def draw_player_fish(self):
        """绘制当前帧的鱼（按当前位置）"""
        current_frame_surf = self.current_frames[self.current_frame]
        fish_rect = current_frame_surf.get_rect()
        fish_rect.center = (self.fish_x, self.fish_y)
        self.screen.blit(current_frame_surf, fish_rect)

    def load_gif_frames(self, filename):
        """加载指定文件名的GIF帧和延迟（返回帧列表、延迟列表）"""
        gif_path = os.path.join(self.BASE_DIR, "assets", "images", "gif", "myFish", filename)
        frames = []
        delays = []
        try:
            with Image.open(gif_path) as im:
                for frame in ImageSequence.Iterator(im):
                    # 转换为RGBA格式并转为Pygame Surface
                    frame_rgba = frame.convert("RGBA")
                    frame_data = frame_rgba.tobytes()
                    frame_size = frame_rgba.size
                    pygame_frame = pygame.image.fromstring(frame_data, frame_size, "RGBA").convert_alpha()
                    # 缩放帧（固定尺寸，可根据需求调整）
                    pygame_frame = pygame.transform.scale(pygame_frame, (50, 40))
                    frames.append(pygame_frame)
                    # 获取帧延迟（默认100ms）
                    delay = im.info.get("duration", 100)
                    delays.append(delay)
            # 单帧时重复4次（避免无动画）
            if len(frames) == 1:
                frames *= 4
                delays *= 4
        except:
            # 加载失败时用红色半透明矩形替代
            fallback_frame = pygame.Surface((50, 40), pygame.SRCALPHA)
            fallback_frame.fill((255, 0, 0, 180))
            frames = [fallback_frame]
            delays = [100]
        return frames, delays
    

    def update_fish_frame(self, dt):
        """按当前方向的延迟更新鱼的动画帧"""
        if not self.current_delays:
            return
        self.frame_timer += dt
        current_delay = self.current_delays[self.current_frame]
        if self.frame_timer >= current_delay:
            self.frame_timer -= current_delay  # 保留剩余时间，避免误差累积
            self.current_frame = (self.current_frame + 1) % len(self.current_frames)
    def handle_movement(self):
        """处理鱼的移动逻辑（按键检测、位置更新、边界限制）"""
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        new_direction = self.fish_direction
        
        # 处理左右移动
        if keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]:
            dx = -self.move_speed
            new_direction = 'left'
        elif keys[pygame.K_RIGHT] and not keys[pygame.K_LEFT]:
            dx = self.move_speed
            new_direction = 'right'
        
        # 处理上下移动
        if keys[pygame.K_UP] and not keys[pygame.K_DOWN]:
            dy = -self.move_speed
        elif keys[pygame.K_DOWN] and not keys[pygame.K_UP]:
            dy = self.move_speed
        
        # 切换方向（若方向改变）
        if new_direction != self.fish_direction:
            self.fish_direction = new_direction
            self.current_frames, self.current_delays = self.fish_assets[self.fish_direction]
            self.current_frame = 0
            self.frame_timer = 0
        
        # 更新鱼的位置
        self.fish_x += dx
        self.fish_y += dy
        
        # 边界限制：鱼不超出屏幕，且避开顶部UI栏（0-150）
        # X轴：鱼的中心在[鱼宽/2, 屏幕宽-鱼宽/2]之间
        self.fish_x = max(self.fish_width//2, min(self.screen_width - self.fish_width//2, self.fish_x))
        # Y轴：鱼的中心在[UI栏高度+鱼高/2, 屏幕高-鱼高/2]之间
        self.fish_y = max(150 + self.fish_height//2, min(self.screen_height - self.fish_height//2, self.fish_y))

    def start_game(self):
        """游戏主循环"""
        running = True
        while running:
            # 计算距上一帧的时间（毫秒）
            dt = self.clock.tick(self.fps)
            
            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            # 处理移动
            self.handle_movement()
            
            # 更新鱼的动画帧
            self.update_fish_frame(dt)
            
            # 绘制所有元素
            self.draw_ui()
            self.draw_player_fish()
            
            # 更新屏幕显示
            pygame.display.flip()
        
        pygame.quit()

if __name__ == "__main__":
    test = game()
    test.start_game()

