import pygame
import os
from PIL import Image, ImageSequence
from .constants import *

#工具函数和资源加载逻辑

def get_fish_scale(size, base_scale, growth_scale):
    """根据size计算鱼的像素尺寸"""
    if size < 1:
        size = 1
    w = base_scale[0] + (size - 1) * growth_scale[0]
    h = base_scale[1] + (size - 1) * growth_scale[1]
    return (w, h)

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