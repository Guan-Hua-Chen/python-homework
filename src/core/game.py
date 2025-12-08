import pygame
import os
import random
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
        #背景
        pygame.init()
        self.screen = pygame.display.set_mode((1000, 800))
        pygame.display.set_caption("游戏界面")
        # 获取src目录
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.IMAGE_PATH = os.path.join(self.BASE_DIR, "assets", "images", "jpg", "back_ground.jpg")
        player_image = pygame.image.load(self.IMAGE_PATH)
        self.image = pygame.transform.scale(player_image, (1000,800))
        
        self.screen.blit(self.image, (0,0))
        #顶层---分数展示，血量展示,初始化玩家
        #绘制展示方框
        # 生成相近颜色（微调RGB值）
        similar_color = (0, 73, 175)
        rect_score_pos = (0, 0, 1000, 150)
        pygame.draw.rect(self.screen, similar_color, rect_score_pos)
        self.player1 = player_fish()
        #显示总分与玩家信息
        # 渲染并绘制文字（血量+总分）
        self.draw_text()

        pygame.display.flip()

    def draw_text(self):
        """绘制血量和总分文字"""
        # 初始化字体（系统字体：Arial，字号40；若Arial不存在，用默认字体None）
        font = pygame.font.SysFont("SimHei", 20)
        text_color = (255, 255, 255)  # 文字颜色（白色，与蓝色背景对比明显）
        
        #玩家提示
        player_text = font.render("玩家1",True,text_color)
        player_rect = player_text.get_rect(center=(100, 75))
        self.screen.blit(player_text, player_rect)
        # 渲染血量文字
        blood_text = font.render(f"血量: {self.player1.blood}", True, text_color)
        # 血量位置：展示方框左侧居中（x=300, y=75为中心坐标）
        blood_rect = blood_text.get_rect(center=(300, 75))
        self.screen.blit(blood_text, blood_rect)
        
        # 渲染总分文字
        score_text = font.render(f"总分: {self.player1.score}", True, text_color)
        # 总分位置：展示方框正中心（x=500, y=75为中心坐标）
        score_rect = score_text.get_rect(center=(500, 75))
        self.screen.blit(score_text, score_rect)


    def start_game(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
        pygame.quit()

# test = game()
# test.start_game()

