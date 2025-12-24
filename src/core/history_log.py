import pygame
import os
import json
import sys

# 将导入移到函数内部
# 先定义全局变量，避免导入时报错
LoginScreen = None

class HistoryLog:
    def __init__(self):
        # 检查pygame是否已初始化，避免重复初始化
        if not pygame.get_init():
            pygame.init()
        
        # 设置标题
        pygame.display.set_caption("游戏历史记录")

        self.WINDOW_SIZE = (1000, 800)
        self.screen = pygame.display.set_mode(self.WINDOW_SIZE)
        self.clock = pygame.time.Clock()

        # 颜色定义
        self.BACKGROUND_COLOR = (50, 50, 50)  # 深灰色背景
        self.HEADER_COLOR = (0, 73, 175)      # 蓝色标题栏
        self.TEXT_COLOR = (255, 255, 255)     # 白色文字
        self.HIGHLIGHT_COLOR = (100, 121, 164) # 按钮颜色

        # 字体设置
        pygame.font.init()
        self.title_font = self._get_font("SimHei", 36)
        self.header_font = self._get_font("SimHei", 24)
        self.content_font = self._get_font("SimHei", 20)
        self.tip_font = self._get_font("SimHei", 18)

        # 记录文件路径
        self.BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.RECORD_DIR = os.path.join(self.BASE_DIR, "record")
        self.RECORD_FILE_SINGLE = os.path.join(self.RECORD_DIR, "game_record_single.json")
        self.RECORD_FILE_DOUBLE = os.path.join(self.RECORD_DIR, "game_record_double.json")
        
        # 确保record文件夹存在
        os.makedirs(self.RECORD_DIR, exist_ok=True)
        
        # 加载游戏记录
        self.game_records = self.load_game_records()

    def _get_font(self, font_name, size):
        # 获取字体
        try:
            return pygame.font.SysFont([font_name, "Microsoft YaHei", "Arial"], size)
        except:
            return pygame.font.Font(None, size)

    def load_game_records(self):
        # 从JSON文件加载游戏记录
        all_records = []
        
        # 加载单人模式记录
        single_records = self._load_records_from_file(self.RECORD_FILE_SINGLE, "单人模式")
        all_records.extend(single_records)
        
        # 加载双人模式记录
        double_records = self._load_records_from_file(self.RECORD_FILE_DOUBLE, "双人模式")
        all_records.extend(double_records)
        
        # 按游玩次数排序
        all_records.sort(key=lambda x: x['play_count'])
        return all_records

    def _load_records_from_file(self, file_path, mode):
        # 从单个文件加载记录
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                records = json.load(f)
            # 确保加载的是列表，且包含必要字段
            if isinstance(records, list):
                # 过滤无效记录（缺少play_count或score的记录）
                valid_records = []
                for record in records:
                    if isinstance(record, dict) and "play_count" in record:
                        # 添加模式信息
                        record_with_mode = record.copy()
                        record_with_mode['mode'] = mode
                        valid_records.append(record_with_mode)
                return valid_records
            else:
                return []
        except FileNotFoundError:
            # 如果文件不存在，返回空列表
            return []
        except json.JSONDecodeError:
            # 如果文件格式错误，返回空列表
            print(f"警告：{file_path} 文件格式错误，已重置记录")
            return []
        except Exception as e:
            # 捕获其他异常，避免程序崩溃
            print(f"加载记录时出错：{e}")
            return []

    def draw_header(self):
        # 绘制标题栏
        pygame.draw.rect(self.screen, self.HEADER_COLOR, (0, 0, self.WINDOW_SIZE[0], 80))
        
        title_text = self.title_font.render("游戏历史记录", True, self.TEXT_COLOR)
        title_rect = title_text.get_rect(center=(self.WINDOW_SIZE[0] // 2, 40))
        self.screen.blit(title_text, title_rect)

    def draw_records(self):
        # 绘制游戏记录
        # 显示提示信息
        tip_text = self.tip_font.render("按ESC键返回开始界面", True, self.TEXT_COLOR)
        tip_rect = tip_text.get_rect(center=(self.WINDOW_SIZE[0] // 2, 100))
        self.screen.blit(tip_text, tip_rect)

        # 如果没有记录
        if not self.game_records:
            no_record_text = self.content_font.render("暂无游戏记录", True, self.TEXT_COLOR)
            no_record_rect = no_record_text.get_rect(center=(self.WINDOW_SIZE[0] // 2, self.WINDOW_SIZE[1] // 2))
            self.screen.blit(no_record_text, no_record_rect)
            return

        # 绘制表头
        header_y = 140
        pygame.draw.rect(self.screen, self.HIGHLIGHT_COLOR, (50, header_y - 25, self.WINDOW_SIZE[0] - 100, 30))
        play_count_text = self.header_font.render("游玩次数", True, self.TEXT_COLOR)
        mode_text = self.header_font.render("模式", True, self.TEXT_COLOR)
        score_text = self.header_font.render("得分", True, self.TEXT_COLOR)
        self.screen.blit(play_count_text, (100, header_y - 20))
        self.screen.blit(mode_text, (self.WINDOW_SIZE[0] // 2, header_y - 20))
        self.screen.blit(score_text, (self.WINDOW_SIZE[0] - 150, header_y - 20))

        # 绘制记录列表（限制显示行数，避免超出窗口）
        start_y = header_y + 20
        row_height = 40
        max_rows = (self.WINDOW_SIZE[1] - start_y) // row_height  # 计算可显示的最大行数
        for i, record in enumerate(self.game_records[-max_rows:]):  # 显示最新的记录
            y_pos = start_y + i * row_height
            
            # 绘制行背景（交替颜色）
            bg_color = (70, 70, 70) if i % 2 == 0 else (60, 60, 60)
            pygame.draw.rect(self.screen, bg_color, (50, y_pos, self.WINDOW_SIZE[0] - 100, row_height - 5))
            
            # 游玩次数
            play_count_surface = self.content_font.render(f"{record['play_count']}", True, self.TEXT_COLOR)
            self.screen.blit(play_count_surface, (100, y_pos + 10))
            
            # 模式
            mode_surface = self.content_font.render(f"{record['mode']}", True, self.TEXT_COLOR)
            self.screen.blit(mode_surface, (self.WINDOW_SIZE[0] // 2, y_pos + 10))
            
            # 得分 - 根据模式显示不同内容
            if record['mode'] == '单人模式':
                score_text = f"{record.get('score', 0)}"
            else:  # 双人模式
                score_text = f"P1:{record.get('score_player1', 0)} P2:{record.get('score_player2', 0)}"
            # 调整双人模式分数显示位置，防止超出窗口
            if record['mode'] == '双人模式':
                score_surface = self.content_font.render(score_text, True, self.TEXT_COLOR)
                # 将双人模式的分数显示位置向左调整
                self.screen.blit(score_surface, (self.WINDOW_SIZE[0] - 200, y_pos + 10))
            else:
                score_surface = self.content_font.render(score_text, True, self.TEXT_COLOR)
                self.screen.blit(score_surface, (self.WINDOW_SIZE[0] - 150, y_pos + 10))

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

    def handle_events(self):
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._return_to_login()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._return_to_login()

    def run(self):
        # 运行历史记录界面
        self.running = True
        while self.running:
            self.handle_events()

            # 绘制界面
            self.screen.fill(self.BACKGROUND_COLOR)
            self.draw_header()
            self.draw_records()

            pygame.display.flip()
            self.clock.tick(60)

# 主程序入口
if __name__ == "__main__":
    history_log = HistoryLog()
    history_log.run()