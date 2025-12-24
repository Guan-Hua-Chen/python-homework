import os
import pygame

pygame.init()

info = pygame.display.Info()
# ======================== 屏幕配置 ========================
SCREEN_WIDTH = info.current_w
SCREEN_HEIGHT = info.current_h
FPS = 60

# ======================== UI配置 ========================
UI_BAR_HEIGHT = 150  # 顶部UI栏高度
UI_FONT_SIZE = 20
UI_BG_COLOR = (0, 73, 175)
UI_TEXT_COLOR = (255, 255, 255)

# ======================== 玩家鱼配置 ========================
PLAYER_MOVE_SPEED = 5
PLAYER_BASE_SCALE = (25, 20)    # size=1的基础尺寸
PLAYER_SCALE_GROWTH = (2.5, 2)   # 每升1级增加的像素
PLAYER_INITIAL_BLOOD = 5        # 初始血量
PLAYER_SPEED_DECREASE_PER_SIZE = 0.05  # 每级速度减少量
PLAYER_MAX_SIZE = 25            # 玩家最大尺寸限制
PLAYER_GROWTH_SCORE = 10        # 每次成长需要的分数

# ======================== 分数奖励配置 ========================
SCORE_PER_SIZE_EATEN = 1        # 每吃掉1级size的鱼获得的基础分数
SCORE_SIZE_MULTIPLIER = 2       # 分数随被吃鱼size的倍数增长（吃掉size为n的鱼，得分 = n * SCORE_PER_SIZE_EATEN * SCORE_SIZE_MULTIPLIER）
SCORE_MIN_EARN = 1              # 最小得分（即使吃掉最小的鱼也能获得一定分数）

# ======================== 敌对鱼配置 ========================
ENEMY_BASE_SCALE = (25, 20)     # size=1的基础尺寸
ENEMY_SCALE_GROWTH = (2.5, 2)    # 每升1级增加的像素
MAX_ENEMY_COUNT = 15             # 屏幕中最大敌对鱼数量
ENEMY_SPAWN_PROBABILITY = 0.08  # 每帧生成新鱼的概率
ENEMY_BIG_FISH_SPAWN_PROBABILITY = 0.4  # 大鱼生成概率（降低）
ENEMY_SPEED_RANGE = (1, 3)      # 敌对鱼速度范围（随尺寸增大减速）
ENEMY_SPAWN_Y_MIN = UI_BAR_HEIGHT + 50  # Y轴最小值
ENEMY_SPAWN_Y_MAX = SCREEN_HEIGHT - 50  # Y轴最大值
ENEMY_SIZE_MAX_RATIO = 3        # 敌方鱼最大size = 玩家size + 此值
ENEMY_SIZE_MIN = 1              # 敌方鱼最小size
ENEMY_SPEED_DECREASE_PER_SIZE = 0.05  # 敌鱼每级速度减少量

# ======================== 资源路径配置 ========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BG_IMAGE_PATH = os.path.join(ASSETS_DIR, "images", "png", "Genshin_back.png")
BGM_PATH = os.path.join(ASSETS_DIR, "music", "品茗尝清心.ogg")
PLAYER_GIF_DIR = os.path.join(ASSETS_DIR, "images", "gif", "myFish")
ENEMY_GIF_DIR = os.path.join(ASSETS_DIR, "images", "gif", "enemyFish")


