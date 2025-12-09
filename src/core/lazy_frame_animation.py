import pygame
import os
import re


class LazyFrameAnimation:
    def __init__(self, folder, window_size, fps=30, max_cache=40):
        # 初始化懒加载帧动画
        self.folder = folder
        self.window_size = window_size
        self.frame_interval = 1000 // fps


        # 提取文件名中的数字序号，用于帧排序
        def extract_index(name):
            m = re.search(r'(\d+)', name)
            return int(m.group(1)) if m else 0


        # 获取并排序所有 PNG 帧图片文件
        self.files = sorted(
            [f for f in os.listdir(folder) if f.lower().endswith(".png")],
            key=extract_index
        )

        # 总帧数
        self.total = len(self.files)  
        # 当前帧索引
        self.index = 0   
        # 上一次帧切换的时间戳             
        self.last_time = pygame.time.get_ticks()  
        # 帧缓存，键为帧索引，值为图片对象
        self.cache = {}    
        # 缓存顺序队列，用于控制缓存淘汰           
        self.cache_order = []  
        # 最大缓存帧数       
        self.max_cache = max_cache    


    def _load_frame(self, idx):
        # 加载指定索引的帧图片，并进行缓存。
        # 防止索引越界，循环播放
        idx %= self.total  
        if idx not in self.cache:
            # 加载图片并缩放到窗口大小
            path = os.path.join(self.folder, self.files[idx])
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.smoothscale(img, self.window_size)

            # 加入缓存
            self.cache[idx] = img
            self.cache_order.append(idx)

            # 超出最大缓存时，移除最早的帧
            if len(self.cache_order) > self.max_cache:
                old = self.cache_order.pop(0)
                self.cache.pop(old, None)

        return self.cache[idx]


    def update(self):
        # 更新当前帧索引，实现按设定帧率切换动画帧。
        now = pygame.time.get_ticks()
        if now - self.last_time >= self.frame_interval:
            # 循环切换到下一帧
            self.index = (self.index + 1) % self.total  
            self.last_time = now

    def draw(self, screen):
        # 在指定屏幕上绘制当前帧。
        frame = self._load_frame(self.index)
        screen.blit(frame, (0, 0))