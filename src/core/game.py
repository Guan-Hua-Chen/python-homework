import pygame
import os
import random
import json
from PIL import Image, ImageSequence

# ======================== 全局常量配置 ========================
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
PLAYER_BASE_SCALE = (50, 40)    # size=1的基础尺寸
# 【核心修改】增大增长幅度，从(5,4)改为(20,16)，视觉效果更明显
PLAYER_SCALE_GROWTH = (20, 16)   # 每升1级增加的像素（宽+20，高+16）
PLAYER_INITIAL_BLOOD = 5        # 初始血量

# 敌对鱼配置
ENEMY_BASE_SCALE = (50, 40)     # size=1的基础尺寸
ENEMY_SCALE_GROWTH = (20, 16)    # 每升1级增加的像素
MAX_ENEMY_COUNT = 5             # 屏幕中最大敌对鱼数量
ENEMY_SPAWN_PROBABILITY = 0.05  # 每帧生成新鱼的概率
ENEMY_SPEED_RANGE = (1, 4)      # 敌对鱼速度范围（随尺寸增大提速）
ENEMY_SPAWN_Y_MIN = UI_BAR_HEIGHT + 50  # Y轴最小值
ENEMY_SPAWN_Y_MAX = SCREEN_HEIGHT - 50  # Y轴最大值
# 敌方鱼尺寸限制：最大为玩家size+1，最小为1（保证有可吞噬的鱼）
ENEMY_SIZE_MAX_RATIO = 1        # 敌方鱼最大size = 玩家size + 此值
ENEMY_SIZE_MIN = 1              # 敌方鱼最小size

# 资源路径配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BG_IMAGE_PATH = os.path.join(ASSETS_DIR, "images", "jpg", "back_ground.jpg")
BGM_PATH = os.path.join(ASSETS_DIR, "music", "品茗尝清心.ogg")
PLAYER_GIF_DIR = os.path.join(ASSETS_DIR, "images", "gif", "myFish")
ENEMY_GIF_DIR = os.path.join(ASSETS_DIR, "images", "gif", "enemyFish")

# ======================== 工具函数 ========================
def get_fish_scale(size, base_scale, growth_scale):
    """根据size计算鱼的像素尺寸"""
    if size < 1:
        size = 1
    w = base_scale[0] + (size - 1) * growth_scale[0]
    h = base_scale[1] + (size - 1) * growth_scale[1]
    return (w, h)

# ======================== 资源加载工具类 ========================
class ResourceLoader:
    """资源加载工具类，统一处理图片、GIF、音频的加载及容错"""

    @staticmethod
    def load_background():
        """加载背景图"""
        try:
            bg_surf = pygame.image.load(BG_IMAGE_PATH).convert()
            return pygame.transform.scale(bg_surf, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except Exception as e:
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
                    frame_rgba = frame.convert("RGBA")
                    frame_data = frame_rgba.tobytes()
                    frame_size = frame_rgba.size
                    pygame_frame = pygame.image.fromstring(frame_data, frame_size, "RGBA").convert_alpha()
                    pygame_frame = pygame.transform.scale(pygame_frame, scale_size)
                    frames.append(pygame_frame)
                    delay = im.info.get("duration", 100)
                    delays.append(delay)
            if len(frames) == 1:
                frames *= 4
                delays *= 4
        except Exception as e:
            fallback_frame = pygame.Surface(scale_size, pygame.SRCALPHA)
            fallback_frame.fill((255, 0, 0, 180))
            frames = [fallback_frame]
            delays = [100]
        return frames, delays

    @staticmethod
    def load_player_fish_gifs(size):
        """根据玩家size加载对应尺寸的GIF"""
        target_scale = get_fish_scale(size, PLAYER_BASE_SCALE, PLAYER_SCALE_GROWTH)
        return {
            "left": ResourceLoader.load_gif(
                os.path.join(PLAYER_GIF_DIR, "myfish_left.gif"),
                target_scale
            ),
            "right": ResourceLoader.load_gif(
                os.path.join(PLAYER_GIF_DIR, "myfish_right.gif"),
                target_scale
            )
        }

    @staticmethod
    def load_enemy_fish_gifs(size):
        """根据敌对鱼size加载对应尺寸的GIF"""
        target_scale = get_fish_scale(size, ENEMY_BASE_SCALE, ENEMY_SCALE_GROWTH)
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
                target_scale
            )
        return enemy_assets

    @staticmethod
    def load_bgm():
        """加载并播放BGM"""
        try:
            pygame.mixer.music.load(BGM_PATH)
            pygame.mixer.music.play(-1)
            pygame.mixer.music.set_volume(0.5)
        except Exception as e:
            pass

# ======================== 鱼基类 ========================
class Fish:
    """鱼的基类，定义通用属性"""
    def __init__(self, size=1):
        self.size = size
        self.width = 0
        self.height = 0
        self.x = 0
        self.y = 0

    def get_collision_rect(self):
        """获取碰撞检测矩形"""
        return pygame.Rect(
            self.x - self.width//2,
            self.y - self.height//2,
            self.width,
            self.height
        )

# ======================== 玩家鱼类 ========================
class PlayerFish(Fish):
    """玩家操控的鱼"""
    def __init__(self):
        super().__init__(size=1)  # 初始size=1
        # 玩家状态
        self.score = 0
        self.blood = PLAYER_INITIAL_BLOOD  # 初始血量
        self.direction = "right"  # 初始方向
        self.move_speed = PLAYER_MOVE_SPEED

        # 动画相关（加载size=1的帧）
        self.assets = ResourceLoader.load_player_fish_gifs(self.size)
        self.current_frames, self.current_delays = self.assets[self.direction]
        self.current_frame = 0
        self.frame_timer = 0

        # 初始化尺寸（从帧获取）
        self.width = self.current_frames[0].get_width()
        self.height = self.current_frames[0].get_height()

        # 初始位置（屏幕中央）
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2

        # 新增：无敌时间机制
        self.invincible_timer = 0  # 毫秒
        self.INVINCIBLE_DURATION = 500  # 500ms无敌

        # 新增：积分阈值升级机制
        self.level_thresholds = [30, 80, 150, 300, 500]
        self.next_level_index = 0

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

    def grow(self):
        """玩家成长核心逻辑：size+1，更新尺寸和动画"""
        self.size += 1
        # 重新加载对应size的动画帧（视觉尺寸变大）
        self.assets = ResourceLoader.load_player_fish_gifs(self.size)
        self.current_frames, self.current_delays = self.assets[self.direction]
        # 更新碰撞/绘制尺寸
        self.width = self.current_frames[0].get_width()
        self.height = self.current_frames[0].get_height()

    def check_level_up(self):
        """根据积分阈值判断是否升级"""
        while self.next_level_index < len(self.level_thresholds) and self.score >= self.level_thresholds[self.next_level_index]:
            self.grow()
            self.next_level_index += 1

    def eat_enemy(self):
        """吃掉一条敌对鱼，积分+10，并检查升级"""
        self.score += 10
        self.check_level_up()

    def lose_blood(self):
        """扣血逻辑：血量-1，返回是否存活。若处于无敌则不扣血。"""
        if self.invincible_timer > 0:
            return True  # 无敌时不扣血
        self.blood -= 1
        self.invincible_timer = self.INVINCIBLE_DURATION
        return self.blood > 0

    def update_invincible(self, dt):
        """更新无敌计时"""
        if self.invincible_timer > 0:
            self.invincible_timer -= dt
            if self.invincible_timer < 0:
                self.invincible_timer = 0

    def move(self, dx, dy):
        """更新位置并限制边界"""
        self.x += dx
        self.y += dy
        # X轴边界：不超出屏幕左右
        self.x = max(self.width//2, min(SCREEN_WIDTH - self.width//2, self.x))
        # Y轴边界：避开顶部UI栏
        self.y = max(UI_BAR_HEIGHT + self.height//2, min(SCREEN_HEIGHT - self.height//2, self.y))

    def draw(self, screen):
        """绘制玩家鱼，若无敌则闪烁"""
        # 闪烁效果：无敌时每100ms闪一次
        if self.invincible_timer > 0:
            # 计算当前是否显示
            blink = (self.invincible_timer // 100) % 2 == 0
            if not blink:
                return  # 本帧不绘制
        current_frame = self.current_frames[self.current_frame]
        rect = current_frame.get_rect(center=(self.x, self.y))
        screen.blit(current_frame, rect)

# ======================== 敌对鱼类 ========================
class EnemyFish(Fish):
    """敌对鱼"""
    def __init__(self, fish_type, direction, start_x, start_y, speed, size):
        super().__init__(size=size)
        # 敌对鱼属性
        self.fish_type = fish_type
        self.direction = direction
        self.speed = speed

        # 加载对应动画资源（根据size）
        enemy_assets = ResourceLoader.load_enemy_fish_gifs(size)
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
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("游戏")
        self.clock = pygame.time.Clock()

        # 加载资源
        self.bg_surf = ResourceLoader.load_background()
        ResourceLoader.load_bgm()

        # 初始化游戏对象
        self.player = PlayerFish()
        self.enemy_fishes = []
        self.spawn_initial_enemies()

        # 新增：游玩记录文件路径，保存到src/record/game_record.json
        record_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "record")
        os.makedirs(record_dir, exist_ok=True)
        self.record_file = os.path.join(record_dir, "game_record.json")
        
        # 游戏结束状态
        self.game_over = False

    def spawn_initial_enemies(self):
        """初始生成少量敌对鱼，包含比玩家小和大的鱼，提升挑战性"""
        initial_count = min(3, MAX_ENEMY_COUNT)
        # 1. 比玩家小
        self.spawn_random_enemy(force_size=self.player.size - 1 if self.player.size > 1 else 1)
        # 2. 比玩家大
        self.spawn_random_enemy(force_size=self.player.size + 1)
        # 3. 随机
        for _ in range(initial_count - 2):
            self.spawn_random_enemy()

    def get_enemy_size_range(self):
        """根据玩家当前size获取敌方鱼size范围"""
        min_size = ENEMY_SIZE_MIN
        max_size = self.player.size + ENEMY_SIZE_MAX_RATIO
        return (min_size, max_size)

    def spawn_random_enemy(self, force_size=None):
        """生成一条随机属性的敌对鱼（动态size），可指定size"""
        # 1. 随机选择鱼类型
        fish_type = random.choice(["fish1", "fish2", "fish3"])
        # 2. 随机选择移动方向
        direction = random.choice(["left", "right"])
        # 3. 动态获取敌方鱼size范围并随机size
        min_size, max_size = self.get_enemy_size_range()
        if force_size is not None:
            enemy_size = max(min_size, min(max_size, force_size))
        else:
            # 生成时有一定概率比玩家大或小
            if random.random() < 0.5:
                # 50%概率比玩家小
                enemy_size = random.randint(min_size, max(self.player.size - 1, min_size))
            else:
                # 50%概率比玩家大
                enemy_size = random.randint(min(self.player.size + 1, max_size), max_size)
            # 若范围非法则退回全范围
            if enemy_size < min_size or enemy_size > max_size:
                enemy_size = random.randint(min_size, max_size)
        # 4. 根据size和方向计算初始X位置（屏幕外）
        enemy_scale = get_fish_scale(enemy_size, ENEMY_BASE_SCALE, ENEMY_SCALE_GROWTH)
        start_x = -enemy_scale[0] if direction == "right" else SCREEN_WIDTH + enemy_scale[0]
        # 5. 随机Y位置（合法范围）
        start_y = random.randint(ENEMY_SPAWN_Y_MIN, ENEMY_SPAWN_Y_MAX)
        # 6. 随机速度（尺寸越大，速度略慢）
        speed = random.randint(*ENEMY_SPEED_RANGE) - (enemy_size - 1) * 0.2
        speed = max(0.5, speed)  # 最小速度0.5

        # 生成敌对鱼并添加到列表
        new_enemy = EnemyFish(fish_type, direction, start_x, start_y, speed, enemy_size)
        self.enemy_fishes.append(new_enemy)

    def try_spawn_new_enemy(self):
        """尝试生成新鱼（概率控制+数量限制）"""
        if len(self.enemy_fishes) >= MAX_ENEMY_COUNT:
            return
        if random.random() < ENEMY_SPAWN_PROBABILITY:
            self.spawn_random_enemy()

    def check_collision(self):
        """碰撞检测：处理吞噬/扣血/游戏结束逻辑"""
        player_rect = self.player.get_collision_rect()
        for enemy in self.enemy_fishes[:]:
            enemy_rect = enemy.get_collision_rect()
            if player_rect.colliderect(enemy_rect):
                if self.player.size > enemy.size:
                    self.enemy_fishes.remove(enemy)
                    self.player.eat_enemy()
                elif self.player.size == enemy.size:
                    self.enemy_fishes.remove(enemy)
                    self.player.score += 5
                    self.player.check_level_up()
                else:
                    is_alive = self.player.lose_blood()
                    if not is_alive:
                        self.save_game_record()  # 新增：保存游玩记录
                        self.game_over = True  # 设置游戏结束状态

    def save_game_record(self):
        """保存本次游玩记录到json文件（第几次游玩，得分）"""
        # 读取已有记录
        try:
            with open(self.record_file, "r", encoding="utf-8") as f:
                records = json.load(f)
        except Exception:
            records = []
        # 新增本次记录
        play_count = len(records) + 1
        record = {
            "play_count": play_count,
            "score": self.player.score
        }
        records.append(record)
        # 写回文件
        with open(self.record_file, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    def show_game_over_dialog(self):
        """显示游戏结束对话框"""
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))  # 半透明黑色
        self.screen.blit(overlay, (0, 0))

        # 对话框主体
        dialog_width = 500
        dialog_height = 300
        dialog_x = (SCREEN_WIDTH - dialog_width) // 2
        dialog_y = (SCREEN_HEIGHT - dialog_height) // 2
        
        # 绘制对话框背景
        pygame.draw.rect(self.screen, (30, 30, 40), (dialog_x, dialog_y, dialog_width, dialog_height), border_radius=15)
        pygame.draw.rect(self.screen, (70, 130, 180), (dialog_x, dialog_y, dialog_width, dialog_height), 3, border_radius=15)
        
        # 绘制标题
        try:
            title_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 36)
            text_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 24)
            button_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 22)
        except:
            title_font = pygame.font.Font(None, 36)
            text_font = pygame.font.Font(None, 24)
            button_font = pygame.font.Font(None, 22)
        
        title_surf = title_font.render("游戏结束", True, (255, 215, 0))
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 50))
        self.screen.blit(title_surf, title_rect)
        
        # 显示得分
        score_text = f"最终得分: {self.player.score}"
        score_surf = text_font.render(score_text, True, (220, 220, 220))
        score_rect = score_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 100))
        self.screen.blit(score_surf, score_rect)
        
        # 按钮区域
        button_width = 120
        button_height = 40
        button_gap = 50
        
        # 继续游戏按钮
        continue_button_rect = pygame.Rect(
            dialog_x + (dialog_width - button_width * 2 - button_gap) // 2,
            dialog_y + 180,
            button_width,
            button_height
        )
        pygame.draw.rect(self.screen, (70, 130, 180), continue_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (100, 160, 210), continue_button_rect, 2, border_radius=8)
        
        continue_text = button_font.render("继续游戏", True, (255, 255, 255))
        continue_text_rect = continue_text.get_rect(center=continue_button_rect.center)
        self.screen.blit(continue_text, continue_text_rect)
        
        # 返回主菜单按钮
        menu_button_rect = pygame.Rect(
            continue_button_rect.right + button_gap,
            dialog_y + 180,
            button_width,
            button_height
        )
        pygame.draw.rect(self.screen, (220, 80, 60), menu_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (240, 100, 80), menu_button_rect, 2, border_radius=8)
        
        menu_text = button_font.render("返回主菜单", True, (255, 255, 255))
        menu_text_rect = menu_text.get_rect(center=menu_button_rect.center)
        self.screen.blit(menu_text, menu_text_rect)
        
        # 检测按钮点击
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        
        # 继续游戏按钮交互
        if continue_button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (90, 150, 200), continue_button_rect, 2, border_radius=8)
            if mouse_pressed[0]:  # 左键点击
                self.restart_game()
                return "continue"
        
        # 返回主菜单按钮交互
        if menu_button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (240, 120, 100), menu_button_rect, 2, border_radius=8)
            if mouse_pressed[0]:  # 左键点击
                return "menu"
        
        return None

    def restart_game(self):
        """重新开始游戏"""
        # 重置玩家状态
        self.player = PlayerFish()
        self.enemy_fishes = []
        self.spawn_initial_enemies()
        self.game_over = False

    def return_to_main_menu(self):
        """返回主菜单，跳转到begin_login界面"""
        # 恢复音乐
        pygame.mixer.music.unpause()
        # 恢复鼠标可见
        pygame.mouse.set_visible(True)
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        # 导入并运行LoginScreen
        from core.begin_login import LoginScreen
        login_screen = LoginScreen()
        login_screen.run()
        # 不退出pygame，因为login_screen.run()会处理后续流程

    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True

    def update_enemy_fishes(self, dt):
        """更新敌对鱼（动画+移动+清理）"""
        for enemy in self.enemy_fishes[:]:
            enemy.update_frame(dt)
            enemy.move()
            if enemy.is_out_of_screen():
                self.enemy_fishes.remove(enemy)
        self.try_spawn_new_enemy()

    def update_player_invincible(self, dt):
        """更新玩家无敌计时"""
        self.player.update_invincible(dt)

    def handle_player_movement(self):
        """处理玩家移动输入"""
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        new_direction = self.player.direction

        if keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]:
            dx = -self.player.move_speed
            new_direction = "left"
        elif keys[pygame.K_RIGHT] and not keys[pygame.K_LEFT]:
            dx = self.player.move_speed
            new_direction = "right"

        if keys[pygame.K_UP] and not keys[pygame.K_DOWN]:
            dy = -self.player.move_speed
        elif keys[pygame.K_DOWN] and not keys[pygame.K_UP]:
            dy = self.player.move_speed

        self.player.switch_direction(new_direction)
        self.player.move(dx, dy)

    def draw_ui(self):
        """绘制顶部UI栏（去除尺寸等级显示）"""
        self.screen.fill(UI_BG_COLOR, (0, 0, SCREEN_WIDTH, UI_BAR_HEIGHT))
        try:
            font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], UI_FONT_SIZE)
        except:
            font = pygame.font.Font(None, UI_FONT_SIZE)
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
        self.screen.blit(self.bg_surf, (0, 0))
        self.draw_ui()
        self.player.draw(self.screen)
        for enemy in self.enemy_fishes:
            enemy.draw(self.screen)

    def run(self):
        """游戏主循环"""
        running = True
        while running:
            dt = self.clock.tick(FPS)

            # 事件处理
            running = self.handle_events()

            # 如果游戏结束，显示对话框
            if self.game_over:
                # 绘制游戏画面
                self.draw_all()
                
                # 显示游戏结束对话框
                choice = self.show_game_over_dialog()
                
                if choice == "continue":
                    # 继续游戏，继续主循环
                    pass
                elif choice == "menu":
                    # 返回主菜单
                    self.return_to_main_menu()
                    return  # 直接返回，而不是退出pygame
                    
                # 刷新屏幕
                pygame.display.flip()
                continue

            # 逻辑更新
            self.handle_player_movement()
            self.player.update_frame(dt)
            self.update_player_invincible(dt)
            self.update_enemy_fishes(dt)
            self.check_collision()  # 碰撞检测：吞噬/扣血/结束

            # 绘制
            self.draw_all()

            # 刷新屏幕
            pygame.display.flip()

        pygame.quit()

# ======================== 主函数 ========================
if __name__ == "__main__":
    game = Game()
    game.run()