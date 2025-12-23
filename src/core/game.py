import pygame
import json
import os
from .constants import *
import random
from .utils import ResourceLoader, get_fish_scale
from .fish import PlayerFish, EnemyFish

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
        """碰撞检测：改用面积判断大小，处理吞噬/扣血/游戏结束逻辑"""
        player_rect = self.player.get_collision_rect()
        # 计算玩家鱼的实际面积
        player_area = self.player.get_area()
        
        for enemy in self.enemy_fishes[:]:
            enemy_rect = enemy.get_collision_rect()
            if player_rect.colliderect(enemy_rect):
                # 计算敌方鱼的实际面积
                enemy_area = enemy.get_area()
                
                # 仅当玩家面积严格大于敌方时，才能吞噬
                if player_area > enemy_area:
                    self.enemy_fishes.remove(enemy)
                    self.player.grow()
                else:
                    # 敌方面积 >= 玩家面积，扣血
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
        try:
            from core.begin_login import LoginScreen
            login_screen = LoginScreen()
            login_screen.run()
        except ImportError:
            # 若找不到begin_login，直接退出游戏
            pygame.quit()
            exit()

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

if __name__ == '__main__':
    test = Game()
    test.run()