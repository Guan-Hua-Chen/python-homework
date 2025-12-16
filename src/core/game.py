import pygame
import os
from PIL import Image, ImageSequence
import random


# 屏幕配置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
FPS = 60

# UI配置
UI_BAR_HEIGHT = 150  # 顶部UI栏高度
UI_FONT_SIZE = 20
UI_BG_COLOR = (0, 73, 175)
UI_TEXT_COLOR = (255, 255, 255)

# 玩家鱼配置
PLAYER_MOVE_SPEED = 5
PLAYER_FISH_SCALE = (50, 40)

# 敌对鱼配置
ENEMY_FISH_SCALE = (50, 40)
ENEMY_MOVE_SPEED = 2
MAX_ENEMY_COUNT = 5  # 屏幕中最大敌对鱼数量
ENEMY_SPAWN_PROBABILITY = 0.05  # 每帧生成新鱼的概率（0~1）
ENEMY_SPEED_RANGE = (1, 3)  # 敌对鱼速度范围（最小1，最大3）
ENEMY_SPAWN_Y_MIN = UI_BAR_HEIGHT + 50  # Y轴最小值（避开UI栏）
ENEMY_SPAWN_Y_MAX = SCREEN_HEIGHT - 50  # Y轴最大值（避开屏幕底部）


# 资源路径配置（基于src目录）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BG_IMAGE_PATH = os.path.join(ASSETS_DIR, "images", "jpg", "back_ground.jpg")
BGM_PATH = os.path.join(ASSETS_DIR, "music", "品茗尝清心.ogg")
PLAYER_GIF_DIR = os.path.join(ASSETS_DIR, "images", "gif", "myFish")
ENEMY_GIF_DIR = os.path.join(ASSETS_DIR, "images", "gif", "enemyFish")


class ResourceLoader:
    """资源加载工具类，统一处理图片、GIF、音频的加载及容错"""

    @staticmethod
    def load_background():
        """加载背景图"""
        try:
            bg_surf = pygame.image.load(BG_IMAGE_PATH).convert()
            return pygame.transform.scale(bg_surf, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except Exception as e:
            print(f"背景图加载失败: {e}")
            # 返回灰色默认背景
            bg_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            bg_surf.fill((200, 200, 200))
            return bg_surf

    @staticmethod
    def load_gif(gif_path, scale_size):
        """加载GIF并返回(帧列表, 延迟列表)"""
        frames = []
        delays = []
        try:
            with Image.open(gif_path) as im:
                for frame in ImageSequence.Iterator(im):
                    # 转换为RGBA格式保留透明
                    frame_rgba = frame.convert("RGBA")
                    # 转为Pygame Surface
                    frame_data = frame_rgba.tobytes()
                    frame_size = frame_rgba.size
                    pygame_frame = pygame.image.fromstring(frame_data, frame_size, "RGBA").convert_alpha()
                    # 缩放帧
                    pygame_frame = pygame.transform.scale(pygame_frame, scale_size)
                    frames.append(pygame_frame)
                    # 获取帧延迟（默认100ms）
                    delay = im.info.get("duration", 100)
                    delays.append(delay)
            # 单帧时重复4次避免无动画
            if len(frames) == 1:
                frames *= 4
                delays *= 4
        except Exception as e:
            print(f"GIF加载失败 {gif_path}: {e}")
            # 返回红色半透明默认帧
            fallback_frame = pygame.Surface(scale_size, pygame.SRCALPHA)
            fallback_frame.fill((255, 0, 0, 180))
            frames = [fallback_frame]
            delays = [100]
        return frames, delays

    @staticmethod
    def load_player_fish_gifs():
        """加载玩家鱼左右方向GIF"""
        return {
            "left": ResourceLoader.load_gif(
                os.path.join(PLAYER_GIF_DIR, "myfish_left.gif"),
                PLAYER_FISH_SCALE
            ),
            "right": ResourceLoader.load_gif(
                os.path.join(PLAYER_GIF_DIR, "myfish_right.gif"),
                PLAYER_FISH_SCALE
            )
        }

    @staticmethod
    def load_enemy_fish_gifs():
        """加载所有敌对鱼GIF"""
        enemy_gif_map = {
            "fish1_left": "fish1_l.gif",
            "fish1_right": "fish1_r.gif",
            "fish2_left": "fish2_l.gif",
            "fish2_right": "fish2_r.gif",
            "fish3_left": "fish3_l.gif",
            "fish3_right": "fish3_r.gif"
        }
        enemy_assets = {}
        for asset_key, filename in enemy_gif_map.items():
            enemy_assets[asset_key] = ResourceLoader.load_gif(
                os.path.join(ENEMY_GIF_DIR, filename),
                ENEMY_FISH_SCALE
            )
        return enemy_assets

    @staticmethod
    def load_bgm():
        """加载并播放BGM"""
        try:
            pygame.mixer.music.load(BGM_PATH)
            pygame.mixer.music.play(-1)  # 循环播放
            pygame.mixer.music.set_volume(0.5)  # 统一音量
        except Exception as e:
            print(f"BGM加载失败: {e}")


class Fish:
    """鱼的基类，定义通用属性"""
    def __init__(self, size=1):
        self.size = size
        self.width = 0
        self.height = 0
        self.x = 0
        self.y = 0

# ======================== 玩家鱼类 ========================
class PlayerFish(Fish):
    """玩家操控的鱼"""
    def __init__(self, fish_assets):
        super().__init__()
        # 玩家状态
        self.score = 0
        self.blood = 5
        self.direction = "right"  # 初始方向
        self.move_speed = PLAYER_MOVE_SPEED

        # 动画相关
        self.assets = fish_assets
        self.current_frames, self.current_delays = self.assets[self.direction]
        self.current_frame = 0
        self.frame_timer = 0

        # 初始化尺寸（从帧获取）
        self.width = self.current_frames[0].get_width()
        self.height = self.current_frames[0].get_height()

        # 初始位置（屏幕中央）
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2

    def update_frame(self, dt):
        """更新动画帧"""
        if not self.current_delays:
            return
        self.frame_timer += dt
        current_delay = self.current_delays[self.current_frame]
        if self.frame_timer >= current_delay:
            self.frame_timer -= current_delay
            self.current_frame = (self.current_frame + 1) % len(self.current_frames)

    def switch_direction(self, new_direction):
        """切换移动方向（更新动画帧）"""
        if new_direction != self.direction:
            self.direction = new_direction
            self.current_frames, self.current_delays = self.assets[self.direction]
            self.current_frame = 0
            self.frame_timer = 0

    def move(self, dx, dy):
        """更新位置并限制边界"""
        # 更新坐标
        self.x += dx
        self.y += dy

        # X轴边界：不超出屏幕左右
        self.x = max(self.width//2, min(SCREEN_WIDTH - self.width//2, self.x))
        # Y轴边界：避开顶部UI栏
        self.y = max(UI_BAR_HEIGHT + self.height//2, min(SCREEN_HEIGHT - self.height//2, self.y))

    def draw(self, screen):
        """绘制玩家鱼"""
        current_frame = self.current_frames[self.current_frame]
        rect = current_frame.get_rect(center=(self.x, self.y))
        screen.blit(current_frame, rect)



# ======================== 敌对鱼类 ========================
class EnemyFish(Fish):
    """敌对鱼"""
    def __init__(self, fish_type, direction, start_x, start_y,speed):
        super().__init__()
        # 敌对鱼属性
        self.fish_type = fish_type
        self.direction = direction
        self.speed = speed

        # 加载对应动画资源
        enemy_assets = ResourceLoader.load_enemy_fish_gifs()
        self.current_frames, self.current_delays = enemy_assets[f"{fish_type}_{direction}"]
        
        # 动画相关
        self.current_frame = 0
        self.frame_timer = 0

        # 初始化尺寸和位置
        self.width = self.current_frames[0].get_width()
        self.height = self.current_frames[0].get_height()
        self.x = start_x
        self.y = start_y

    def update_frame(self, dt):
        """更新动画帧"""
        if not self.current_delays:
            return
        self.frame_timer += dt
        current_delay = self.current_delays[self.current_frame]
        if self.frame_timer >= current_delay:
            self.frame_timer -= current_delay
            self.current_frame = (self.current_frame + 1) % len(self.current_frames)

    def move(self):
        """沿方向移动"""
        if self.direction == "right":
            self.x += self.speed
        elif self.direction == "left":
            self.x -= self.speed

    def is_out_of_screen(self):
        """检测是否完全离开屏幕"""
        if self.direction == "right":
            return self.x > SCREEN_WIDTH + self.width // 2
        elif self.direction == "left":
            return self.x < -self.width // 2

    def draw(self, screen):
        """绘制敌对鱼"""
        current_frame = self.current_frames[self.current_frame]
        rect = current_frame.get_rect(center=(self.x, self.y))
        screen.blit(current_frame, rect)

# ======================== 游戏核心类 ========================
class Game:
    """游戏核心类，负责整体调度"""
    def __init__(self):
        # 初始化Pygame
        pygame.init()
        pygame.mixer.init()  # 音频初始化
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("游戏")
        self.clock = pygame.time.Clock()

        # 加载资源
        self.bg_surf = ResourceLoader.load_background()
        ResourceLoader.load_bgm()

        # 初始化游戏对象
        self.player = PlayerFish(ResourceLoader.load_player_fish_gifs())
        self.enemy_fishes = []
        self.spawn_initial_enemies()

    def spawn_initial_enemies(self):
        """初始生成少量敌对鱼（避免开局满屏）"""
        initial_count = min(2, MAX_ENEMY_COUNT)
        for _ in range(initial_count):
            self.spawn_random_enemy()

    def spawn_random_enemy(self):
        """生成一条随机属性的敌对鱼"""
        # 1. 随机选择鱼类型
        fish_type = random.choice(["fish1", "fish2", "fish3"])
        # 2. 随机选择移动方向
        direction = random.choice(["left", "right"])
        # 3. 根据方向计算初始X位置（屏幕外）
        if direction == "right":
            # right方向：从左侧外生成（向左→右移动）
            start_x = -self._get_enemy_width(fish_type)
        else:
            # left方向：从右侧外生成（向右→左移动）
            start_x = SCREEN_WIDTH + self._get_enemy_width(fish_type)
        # 4. 随机Y位置（合法范围）
        start_y = random.randint(ENEMY_SPAWN_Y_MIN, ENEMY_SPAWN_Y_MAX)
        # 5. 随机速度（范围内整数）
        speed = random.randint(*ENEMY_SPEED_RANGE)

        # 生成敌对鱼并添加到列表
        new_enemy = EnemyFish(fish_type, direction, start_x, start_y, speed)
        self.enemy_fishes.append(new_enemy)
        print(f"生成新敌对鱼: {fish_type}_{direction}, 速度: {speed}, 位置: ({start_x}, {start_y})")


    def spawn_enemy_fishes(self):
        """生成初始两条敌对鱼（fish1：左→右、右→左）"""
        # 左→右的fish1
        enemy1 = EnemyFish(
            fish_type="fish1",
            direction="right",
            start_x=-50,
            start_y=random.randint(ENEMY_SPAWN_Y_MIN, ENEMY_SPAWN_Y_MAX)
        )
        # 右→左的fish1
        enemy2 = EnemyFish(
            fish_type="fish1",
            direction="left",
            start_x=SCREEN_WIDTH + 50,
            start_y=random.randint(ENEMY_SPAWN_Y_MIN, ENEMY_SPAWN_Y_MAX)
        )
        self.enemy_fishes.extend([enemy1, enemy2])

    def _get_enemy_width(self, fish_type):
        """获取敌对鱼宽度（用于计算初始X位置）"""
        # 先加载对应GIF的尺寸（避免重复计算）
        enemy_assets = ResourceLoader.load_enemy_fish_gifs()
        frames, _ = enemy_assets[f"{fish_type}_right"]
        return frames[0].get_width()

    def try_spawn_new_enemy(self):
        """尝试生成新鱼（概率控制+数量限制）"""
        # 1. 检查当前数量是否已达上限
        if len(self.enemy_fishes) >= MAX_ENEMY_COUNT:
            return
        # 2. 按概率随机生成
        if random.random() < ENEMY_SPAWN_PROBABILITY:
            self.spawn_random_enemy()

    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True

    def update_enemy_fishes(self, dt):
        """更新敌对鱼（动画+移动+清理）"""
        # 遍历副本避免删除元素出错
        for enemy in self.enemy_fishes[:]:
            enemy.update_frame(dt)
            enemy.move()
            # 清理屏幕外的鱼
            if enemy.is_out_of_screen():
                self.enemy_fishes.remove(enemy)
                print(f"移除屏幕外的敌对鱼: {enemy.fish_type}_{enemy.direction}")
        
        # 清理后尝试生成新鱼
        self.try_spawn_new_enemy()

    def handle_player_movement(self):
        """处理玩家移动输入"""
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        new_direction = self.player.direction

        # 左右移动
        if keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]:
            dx = -self.player.move_speed
            new_direction = "left"
        elif keys[pygame.K_RIGHT] and not keys[pygame.K_LEFT]:
            dx = self.player.move_speed
            new_direction = "right"

        # 上下移动
        if keys[pygame.K_UP] and not keys[pygame.K_DOWN]:
            dy = -self.player.move_speed
        elif keys[pygame.K_DOWN] and not keys[pygame.K_UP]:
            dy = self.player.move_speed

        # 切换方向并移动
        self.player.switch_direction(new_direction)
        self.player.move(dx, dy)

    def draw_ui(self):
        """绘制顶部UI栏"""
        # 绘制UI背景
        self.screen.fill(UI_BG_COLOR, (0, 0, SCREEN_WIDTH, UI_BAR_HEIGHT))

        # 加载字体（兼容中文）
        try:
            font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], UI_FONT_SIZE)
        except:
            font = pygame.font.Font(None, UI_FONT_SIZE)

        # 绘制玩家信息
        self._draw_text(font, f"玩家1", (100, UI_BAR_HEIGHT//2))
        self._draw_text(font, f"血量: {self.player.blood}", (300, UI_BAR_HEIGHT//2))
        self._draw_text(font, f"总分: {self.player.score}", (500, UI_BAR_HEIGHT//2))

    def _draw_text(self, font, text, pos):
        """辅助方法：绘制居中文字"""
        text_surf = font.render(text, True, UI_TEXT_COLOR)
        text_rect = text_surf.get_rect(center=pos)
        self.screen.blit(text_surf, text_rect)

    def draw_all(self):
        """绘制所有游戏元素"""
        # 绘制背景
        self.screen.blit(self.bg_surf, (0, 0))
        # 绘制UI
        self.draw_ui()
        # 绘制玩家
        self.player.draw(self.screen)
        # 绘制敌对鱼
        for enemy in self.enemy_fishes:
            enemy.draw(self.screen)

    def run(self):
        """游戏主循环"""
        running = True
        while running:
            dt = self.clock.tick(FPS)  # 每帧耗时（毫秒）

            # 事件处理
            running = self.handle_events()

            # 逻辑更新
            self.handle_player_movement()
            self.player.update_frame(dt)
            self.update_enemy_fishes(dt)

            # 绘制
            self.draw_all()

            # 刷新屏幕
            pygame.display.flip()

        # 退出游戏
        pygame.quit()

# ======================== 主函数 ========================
if __name__ == "__main__":
    game = Game()
    game.run()

