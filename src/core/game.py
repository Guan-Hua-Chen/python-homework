import pygame
import json
import os
from .constants import *
import random
from .utils import ResourceLoader, get_fish_scale
from .fish import PlayerFish, EnemyFish

# 将导入移到函数内部
# 先定义全局变量，避免导入时报错
LoginScreen = None

class Game:
    """游戏核心类，负责整体调度"""
    def __init__(self, mode="single"):
        """
        初始化游戏
        :param mode: 游戏模式，"single"表示单人模式，"double"表示双人模式
        """
        # 初始化Pygame
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("吞噬鱼游戏" if mode == "single" else "双人吞噬鱼游戏")
        self.clock = pygame.time.Clock()

        try:
            pygame.key.stop_text_input()
        except:
            pass

        # 设置游戏模式
        self.mode = mode

        # 加载资源
        self.bg_surf = ResourceLoader.load_background()
        ResourceLoader.load_bgm()

        # 初始化游戏对象
        self.player1 = PlayerFish()
        
        # 根据模式初始化玩家2
        if mode == "double":
            self.player2 = PlayerFish()  # 新增玩家2
            # 为玩家2设置不同初始位置
            self.player2.x = self.player1.x + 100  # 右侧
            self.player2.y = SCREEN_HEIGHT // 2
        
        self.enemy_fishes = []
        self.spawn_initial_enemies()

        # 新增：游玩记录文件路径，保存到src/record/game_record.json
        record_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "record")
        os.makedirs(record_dir, exist_ok=True)
        # 根据模式选择不同的记录文件
        if mode == "double":
            self.record_file = os.path.join(record_dir, "game_record_double.json")
        else:
            self.record_file = os.path.join(record_dir, "game_record_single.json")
        
        # 游戏结束状态
        self.game_over = False
        self.game_over_reason = None  # "player1_dead", "player2_dead", "both_dead"

    def spawn_initial_enemies(self):
        """初始生成少量敌对鱼，包含比玩家小和大的鱼，提升挑战性"""
        if self.mode == "double":
            initial_count = min(8, MAX_ENEMY_COUNT)  # 双人模式增加初始敌人数量
            # 1. 比玩家小
            self.spawn_random_enemy(force_size=self.player1.size - 1 if self.player1.size > 1 else 1)
            # 2. 比玩家大
            self.spawn_random_enemy(force_size=self.player1.size + 1)
            # 3. 针对玩家2
            self.spawn_random_enemy(force_size=self.player2.size - 1 if self.player2.size > 1 else 1)
            self.spawn_random_enemy(force_size=self.player2.size + 1)
            # 4. 随机
            for _ in range(initial_count - 4):
                self.spawn_random_enemy()
        else:  # 单人模式
            initial_count = min(5, MAX_ENEMY_COUNT)  # 单人模式增加初始敌人数量
            # 1. 比玩家小
            self.spawn_random_enemy(force_size=self.player1.size - 1 if self.player1.size > 1 else 1)
            # 2. 比玩家大
            self.spawn_random_enemy(force_size=self.player1.size + 1)
            # 3. 随机
            for _ in range(initial_count - 2):
                self.spawn_random_enemy()

    def get_enemy_size_range(self):
        """根据当前模式获取敌方鱼size范围"""
        if self.mode == "double":
            max_player_size = max(self.player1.size, self.player2.size)
        else:
            max_player_size = self.player1.size
            
        min_size = ENEMY_SIZE_MIN
        max_size = max_player_size + ENEMY_SIZE_MAX_RATIO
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
            # 生成时根据概率决定是否生成大鱼
            if random.random() < ENEMY_BIG_FISH_SPAWN_PROBABILITY:
                # 生成大鱼（比当前最小玩家大）
                if self.mode == "double":
                    max_player_size = max(self.player1.size, self.player2.size)
                else:
                    max_player_size = self.player1.size
                enemy_size = random.randint(min(max_player_size + 1, min_size), max_size)
            else:
                # 生成小鱼（比当前最大玩家小）
                if self.mode == "double":
                    max_player_size = max(self.player1.size, self.player2.size)
                else:
                    max_player_size = self.player1.size
                enemy_size = random.randint(min_size, max(max_player_size - 1, min_size))
            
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
        # 检查玩家1与敌鱼的碰撞
        player1_rect = self.player1.get_collision_rect()
        player1_area = self.player1.get_area()
        
        for enemy in self.enemy_fishes[:]:
            enemy_rect = enemy.get_collision_rect()
            if player1_rect.colliderect(enemy_rect):
                enemy_area = enemy.get_area()
                
                if player1_area > enemy_area:
                    # 计算吃掉的鱼的大小
                    eaten_size = enemy.size
                    self.enemy_fishes.remove(enemy)
                    self.player1.grow(eaten_size)  # 传递被吃鱼的大小
                else:
                    is_alive = self.player1.lose_blood()
                    if not is_alive:
                        if self.mode == "double":
                            # 双人模式下检查玩家2状态
                            if self.player2.blood <= 0:
                                self.game_over_reason = "both_dead"
                            else:
                                self.game_over_reason = "player1_dead"
                        else:
                            # 单人模式
                            self.game_over_reason = "player1_dead"
                        self.save_game_record()
                        self.game_over = True

        # 双人模式下检查玩家2与敌鱼的碰撞
        if self.mode == "double":
            player2_rect = self.player2.get_collision_rect()
            player2_area = self.player2.get_area()
            
            for enemy in self.enemy_fishes[:]:
                enemy_rect = enemy.get_collision_rect()
                if player2_rect.colliderect(enemy_rect):
                    enemy_area = enemy.get_area()
                    
                    if player2_area > enemy_area:
                        # 计算吃掉的鱼的大小
                        eaten_size = enemy.size
                        self.enemy_fishes.remove(enemy)
                        self.player2.grow(eaten_size)  # 传递被吃鱼的大小
                    else:
                        is_alive = self.player2.lose_blood()
                        if not is_alive:
                            # 检查玩家1状态
                            if self.player1.blood <= 0:
                                self.game_over_reason = "both_dead"
                            else:
                                self.game_over_reason = "player2_dead"
                            self.save_game_record()
                            self.game_over = True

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
        if self.mode == "double":
            record = {
                "play_count": play_count,
                "score_player1": self.player1.score,
                "score_player2": self.player2.score,
                "winner": "player1" if self.player1.score > self.player2.score else "player2",
                "mode": "double"
            }
        else:
            record = {
                "play_count": play_count,
                "score": self.player1.score,
                "mode": "single"
            }
        records.append(record)
        # 写回文件
        with open(self.record_file, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    def show_game_over_dialog(self):
        """显示游戏结束对话框（支持双人模式）"""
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
        
        # 根据游戏结束原因显示不同标题
        if self.game_over_reason == "player1_dead":
            title_text = "玩家1游戏结束" if self.mode == "double" else "游戏结束"
        elif self.game_over_reason == "player2_dead":
            title_text = "玩家2游戏结束"
        elif self.game_over_reason == "both_dead":
            title_text = "游戏结束"
        else:
            title_text = "游戏结束"
            
        title_surf = title_font.render(title_text, True, (255, 215, 0))
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 50))
        self.screen.blit(title_surf, title_rect)
        
        # 显示得分信息
        if self.mode == "double":
            score_text = f"玩家1得分: {self.player1.score} | 玩家2得分: {self.player2.score}"
        else:
            score_text = f"最终得分: {self.player1.score}"
        
        score_surf = text_font.render(score_text, True, (220, 220, 220))
        score_rect = score_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 100))
        self.screen.blit(score_surf, score_rect)
        
        # 显示游戏结束原因
        if self.game_over_reason == "player1_dead":
            reason_text = "玩家1被吃掉了"
        elif self.game_over_reason == "player2_dead":
            reason_text = "玩家2被吃掉了"
        elif self.game_over_reason == "both_dead":
            reason_text = "两个玩家都被吃掉了"
        else:
            reason_text = "游戏结束"
        
        reason_surf = text_font.render(reason_text, True, (220, 220, 220))
        reason_rect = reason_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 130))
        self.screen.blit(reason_surf, reason_rect)
        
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
        self.player1 = PlayerFish()
        
        if self.mode == "double":
            self.player2 = PlayerFish()
            # 为玩家2设置不同初始位置
            self.player2.x = SCREEN_WIDTH - 200
            self.player2.y = SCREEN_HEIGHT // 2
        
        self.enemy_fishes = []
        self.spawn_initial_enemies()
        self.game_over = False
        self.game_over_reason = None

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
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return self.show_quit_dialog()  # 显示退出确认对话框
        return True

    def show_quit_dialog(self):
        # 显示退出游戏确认对话框
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))  # 半透明黑色
        self.screen.blit(overlay, (0, 0))

        # 对话框主体
        dialog_width = 400
        dialog_height = 200
        dialog_x = (SCREEN_WIDTH - dialog_width) // 2
        dialog_y = (SCREEN_HEIGHT - dialog_height) // 2
        
        # 绘制对话框背景
        pygame.draw.rect(self.screen, (30, 30, 40), (dialog_x, dialog_y, dialog_width, dialog_height), border_radius=15)
        pygame.draw.rect(self.screen, (70, 130, 180), (dialog_x, dialog_y, dialog_width, dialog_height), 3, border_radius=15)
        
        # 绘制标题
        try:
            title_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 32)
            text_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 24)
            button_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 22)
        except:
            title_font = pygame.font.Font(None, 32)
            text_font = pygame.font.Font(None, 24)
            button_font = pygame.font.Font(None, 22)
        
        title_text = "确认退出"
        title_surf = title_font.render(title_text, True, (255, 215, 0))
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 50))
        self.screen.blit(title_surf, title_rect)
        
        # 显示提示信息
        prompt_text = "您确定要退出游戏吗？"
        prompt_surf = text_font.render(prompt_text, True, (220, 220, 220))
        prompt_rect = prompt_surf.get_rect(center=(SCREEN_WIDTH // 2, dialog_y + 100))
        self.screen.blit(prompt_surf, prompt_rect)
        
        # 按钮区域
        button_width = 100
        button_height = 40
        button_gap = 50
        
        # 确认退出按钮
        quit_button_rect = pygame.Rect(
            dialog_x + (dialog_width - button_width * 2 - button_gap) // 2,
            dialog_y + 140,
            button_width,
            button_height
        )
        pygame.draw.rect(self.screen, (220, 80, 60), quit_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (240, 100, 80), quit_button_rect, 2, border_radius=8)
        
        quit_text = button_font.render("确认退出", True, (255, 255, 255))
        quit_text_rect = quit_text.get_rect(center=quit_button_rect.center)
        self.screen.blit(quit_text, quit_text_rect)
        
        # 取消按钮
        cancel_button_rect = pygame.Rect(
            quit_button_rect.right + button_gap,
            dialog_y + 140,
            button_width,
            button_height
        )
        pygame.draw.rect(self.screen, (70, 130, 180), cancel_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (100, 160, 210), cancel_button_rect, 2, border_radius=8)
        
        cancel_text = button_font.render("取消", True, (255, 255, 255))
        cancel_text_rect = cancel_text.get_rect(center=cancel_button_rect.center)
        self.screen.blit(cancel_text, cancel_text_rect)
        
        # 检测按钮点击
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()
        
        # 确认退出按钮交互
        if quit_button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (240, 120, 100), quit_button_rect, 2, border_radius=8)
            if mouse_pressed[0]:  # 左键点击
                self.return_to_main_menu()
                return False  # 返回False表示退出游戏循环
        
        # 取消按钮交互
        if cancel_button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (90, 150, 200), cancel_button_rect, 2, border_radius=8)
            if mouse_pressed[0]:  # 左键点击
                return True  # 返回True表示继续游戏循环
        
        # 刷新屏幕显示对话框
        pygame.display.flip()
        
        # 等待用户选择
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:  # ESC键也可以取消退出确认
                        return True
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    mouse_pressed = pygame.mouse.get_pressed()
                    
                    # 确认退出按钮
                    if quit_button_rect.collidepoint(mouse_pos) and mouse_pressed[0]:
                        self.return_to_main_menu()
                        return False
                    # 取消按钮
                    elif cancel_button_rect.collidepoint(mouse_pos) and mouse_pressed[0]:
                        return True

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
        self.player1.update_invincible(dt)
        if self.mode == "double":
            self.player2.update_invincible(dt)

    def handle_player_movement(self):
        keys = pygame.key.get_pressed()
        
        # 处理玩家1（方向键） - 单人和双人模式都需要
        p1_dx, p1_dy = 0, 0
        p1_direction = self.player1.direction

        if keys[pygame.K_LEFT]:
            p1_dx -= self.player1.move_speed
            p1_direction = "left"
        if keys[pygame.K_RIGHT]:
            p1_dx += self.player1.move_speed
            p1_direction = "right"
        if keys[pygame.K_UP]:
            p1_dy -= self.player1.move_speed
        if keys[pygame.K_DOWN]:
            p1_dy += self.player1.move_speed

        if p1_dx != 0 or p1_dy != 0:
            self.player1.switch_direction(p1_direction)
        self.player1.move(p1_dx, p1_dy)

        # 双人模式下处理玩家2（WASD）
        if self.mode == "double":
            p2_dx, p2_dy = 0, 0
            p2_direction = self.player2.direction

            if keys[pygame.K_a]:
                p2_dx -= self.player2.move_speed
                p2_direction = "left"
            if keys[pygame.K_d]:
                p2_dx += self.player2.move_speed
                p2_direction = "right"
            if keys[pygame.K_w]:
                p2_dy -= self.player2.move_speed
            if keys[pygame.K_s]:
                p2_dy += self.player2.move_speed

            if p2_dx != 0 or p2_dy != 0:
                self.player2.switch_direction(p2_direction)
            self.player2.move(p2_dx, p2_dy)

    def draw_ui(self):
        """绘制顶部UI栏（支持双人模式）- 美化版"""
        # 绘制渐变背景
        for y in range(UI_BAR_HEIGHT):
            # 创建从深蓝色到浅蓝色的渐变效果
            color_value = min(100 + y * 2, 200)
            pygame.draw.line(self.screen, (0, color_value//2, color_value), (0, y), (SCREEN_WIDTH, y))
        
        # 绘制半透明覆盖层
        ui_surface = pygame.Surface((SCREEN_WIDTH, UI_BAR_HEIGHT), pygame.SRCALPHA)
        ui_surface.fill((0, 30, 60, 180))
        self.screen.blit(ui_surface, (0, 0))
        
        # 添加分隔线
        pygame.draw.line(self.screen, (100, 180, 255), (0, UI_BAR_HEIGHT-1), (SCREEN_WIDTH, UI_BAR_HEIGHT-1), 2)
        
        try:
            title_font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 28, bold=True)
            font = pygame.font.SysFont(["SimHei", "Microsoft YaHei", "Arial"], 22)
        except:
            title_font = pygame.font.Font(None, 28)
            font = pygame.font.Font(None, 22)
        
        # 绘制游戏标题
        title_text = "吞噬鱼游戏" if self.mode == "single" else "双人吞噬鱼游戏"
        title_surf = title_font.render(title_text, True, (255, 215, 0))
        self.screen.blit(title_surf, (20, 10))
        
        # 绘制玩家1信息面板
        player1_bg = pygame.Rect(20, 50, SCREEN_WIDTH//2 - 30, 80)
        if self.mode == "double":
            player1_bg.width = SCREEN_WIDTH//2 - 40
        pygame.draw.rect(self.screen, (30, 60, 100, 200), player1_bg, border_radius=10)
        pygame.draw.rect(self.screen, (70, 130, 180), player1_bg, 2, border_radius=10)
        
        # 玩家1血量条
        blood_bar_width = 100
        blood_bar_height = 12
        blood_ratio = self.player1.blood / PLAYER_INITIAL_BLOOD
        blood_bar_bg = pygame.Rect(30, 95, blood_bar_width, blood_bar_height)
        pygame.draw.rect(self.screen, (100, 0, 0), blood_bar_bg)
        blood_bar_fill = pygame.Rect(30, 95, int(blood_bar_width * blood_ratio), blood_bar_height)
        blood_color = (0, 200, 0) if blood_ratio > 0.6 else (255, 165, 0) if blood_ratio > 0.3 else (200, 0, 0)
        pygame.draw.rect(self.screen, blood_color, blood_bar_fill)
        
        # 玩家1信息文字
        player1_info1 = f"玩家1 血量: {self.player1.blood}/{PLAYER_INITIAL_BLOOD}"
        player1_info2 = f"分数: {self.player1.score}  等级: {self.player1.size}"
        player1_text1 = font.render(player1_info1, True, (220, 220, 255))
        player1_text2 = font.render(player1_info2, True, (200, 230, 255))
        self.screen.blit(player1_text1, (30, 55))
        self.screen.blit(player1_text2, (30, 75))
        
        # 双人模式下绘制玩家2信息面板
        if self.mode == "double":
            player2_bg = pygame.Rect(SCREEN_WIDTH//2 + 10, 50, SCREEN_WIDTH//2 - 30, 80)
            pygame.draw.rect(self.screen, (60, 30, 100, 200), player2_bg, border_radius=10)
            pygame.draw.rect(self.screen, (180, 70, 130), player2_bg, 2, border_radius=10)
            
            # 玩家2血量条
            blood_ratio = self.player2.blood / PLAYER_INITIAL_BLOOD
            blood_bar_bg = pygame.Rect(SCREEN_WIDTH//2 + 20, 95, blood_bar_width, blood_bar_height)
            pygame.draw.rect(self.screen, (100, 0, 0), blood_bar_bg)
            blood_bar_fill = pygame.Rect(SCREEN_WIDTH//2 + 20, 95, int(blood_bar_width * blood_ratio), blood_bar_height)
            blood_color = (0, 200, 0) if blood_ratio > 0.6 else (255, 165, 0) if blood_ratio > 0.3 else (200, 0, 0)
            pygame.draw.rect(self.screen, blood_color, blood_bar_fill)
            
            # 玩家2信息文字
            player2_info1 = f"玩家2 血量: {self.player2.blood}/{PLAYER_INITIAL_BLOOD}"
            player2_info2 = f"分数: {self.player2.score}  等级: {self.player2.size}"
            player2_text1 = font.render(player2_info1, True, (220, 220, 255))
            player2_text2 = font.render(player2_info2, True, (200, 230, 255))
            self.screen.blit(player2_text1, (SCREEN_WIDTH//2 + 20, 55))
            self.screen.blit(player2_text2, (SCREEN_WIDTH//2 + 20, 75))
        else:
            # 单人模式显示游戏提示
            hint_text = font.render("使用方向键移动", True, (200, 230, 255))
            self.screen.blit(hint_text, (SCREEN_WIDTH - 200, 70))

    def draw_all(self):
        """绘制所有游戏元素"""
        self.screen.blit(self.bg_surf, (0, 0))
        self.draw_ui()
        self.player1.draw(self.screen)
        if self.mode == "double":
            self.player2.draw(self.screen)
        for enemy in self.enemy_fishes:
            enemy.draw(self.screen)

    def _return_to_login(self):
        # 返回登录界面的逻辑
        global LoginScreen
        if LoginScreen is None:
            # 延迟导入，解决循环导入问题
            from core.begin_login import LoginScreen
        
        # 恢复游戏状态
        pygame.mixer.music.unpause()
        pygame.mouse.set_visible(True)
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        
        # 退出当前循环，启动登录界面
        self.running = False  # 标记退出当前循环
        login_screen = LoginScreen()
        login_screen.run()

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
            self.player1.update_frame(dt)
            if self.mode == "double":
                self.player2.update_frame(dt)
            self.update_player_invincible(dt)
            self.update_enemy_fishes(dt)
            self.check_collision()  # 碰撞检测：吞噬/扣血/结束

            # 绘制
            self.draw_all()

            # 刷新屏幕
            pygame.display.flip()

        pygame.quit()


# if __name__ == '__main__':
#     # 可以通过命令行参数选择模式，或者直接指定
#     import sys
#     if len(sys.argv) > 1 and sys.argv[1] == "double":
#         test = Game(mode="double")
#     else:
#         test = Game(mode="single")
#     test.run()