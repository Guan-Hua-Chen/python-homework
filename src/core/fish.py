import pygame
from .constants import *
from .utils import  ResourceLoader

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
    
    def get_area(self):
        """新增：获取鱼的实际显示面积（宽×高）"""
        return self.width * self.height

class PlayerFish(Fish):
    """玩家操控的鱼"""
    def __init__(self):
        super().__init__(size=1)  # 初始size=1
        # 玩家状态
        self.score = 0
        self.blood = PLAYER_INITIAL_BLOOD  # 初始血量
        self.direction = "right"  # 初始方向
        self.base_move_speed = PLAYER_MOVE_SPEED  # 基础移动速度
        self.move_speed = self.base_move_speed

        # 动画相关（加载size=1的帧）
        self.assets = ResourceLoader.load_player_fish_gifs(self.size)
        self.current_frames, self.current_delays = self.assets[self.direction]
        self.current_frame = 0
        self.frame_timer = 0

        # 初始化尺寸（从帧获取）
        self.width = self.current_frames[0].get_width() + 2.5
        self.height = self.current_frames[0].get_height() + 2

        # 初始位置（屏幕中央）
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2

        # 新增：无敌时间机制
        self.invincible_timer = 0  # 毫秒
        self.INVINCIBLE_DURATION = 1000  # 1000ms无敌

        # 新增：成长相关
        self.next_growth_score = PLAYER_GROWTH_SCORE  # 下次成长需要的分数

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

    def grow(self, eaten_fish_size=1):
        """
        玩家成长核心逻辑：根据吃掉的鱼的大小增加分数，达到阈值时size+1，更新尺寸和动画
        :param eaten_fish_size: 被吃掉的鱼的大小
        """
        # 计算吃掉的鱼提供的分数
        base_score = max(SCORE_MIN_EARN, eaten_fish_size + eaten_fish_size * SCORE_PER_SIZE_EATEN)
        earned_score = int(eaten_fish_size * SCORE_SIZE_MULTIPLIER + base_score)
        
        # 增加分数
        self.score += earned_score
        
        # 检查是否达到成长阈值
        if self.score >= self.next_growth_score and self.size < PLAYER_MAX_SIZE:
            self.size += 1
            # 重新加载对应size的动画帧（视觉尺寸变大）
            self.assets = ResourceLoader.load_player_fish_gifs(self.size)
            self.current_frames, self.current_delays = self.assets[self.direction]
            # 更新碰撞/绘制尺寸
            self.width = self.current_frames[0].get_width()
            self.height = self.current_frames[0].get_height()
            
            # 更新速度（尺寸越大速度越慢）
            self.move_speed = max(1.0, self.base_move_speed - (self.size - 1) * PLAYER_SPEED_DECREASE_PER_SIZE)
            
            # 更新下次成长需要的分数
            self.next_growth_score = 2 * self.size * PLAYER_GROWTH_SCORE + self.next_growth_score
            
            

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




class EnemyFish(Fish):
    """敌对鱼"""
    def __init__(self, fish_type, direction, start_x, start_y, speed, size):
        super().__init__(size=size)
        # 敌对鱼属性
        self.fish_type = fish_type
        self.direction = direction
        
        # 根据尺寸计算速度，尺寸越大速度越慢
        self.base_speed = speed
        self.speed = max(0.5, speed - (size - 1) * ENEMY_SPEED_DECREASE_PER_SIZE)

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