from enum import Enum
try:
    import pygame_ce as pygame
except ImportError:
    import pygame
import os
import math


class GameState(Enum):
    """
    游戏状态枚举类
    定义游戏在不同阶段的状态，用于控制游戏流程的切换
    每个状态对应一个场景，确保游戏状态与场景的一致性

    状态列表：
    - WELCOME: 欢迎界面
    - PLAYER_SELECTION: 玩家选择界面
    - LEVEL_SELECTION: 关卡选择界面
    - LEVEL_PLAYING: 关卡进行中
    - GAME_SETTING: 游戏设置界面
    - GAME_ENDING: 游戏结束（成功或失败）
    """
    WELCOME = 1
    PLAYER_SELECTION = 2
    LEVEL_SELECTION = 3
    LEVEL_PLAYING = 4
    GAME_SETTING = 5
    GAME_ENDING = 6


class Anchor(Enum):
    """
    锚点枚举类
    定义界面元素在屏幕上的定位方式，支持五种常见的定位锚点
    通过set_rect静态方法，可以根据锚点类型自动计算元素的正确位置

    锚点类型：
    - TOPLEFT: 左上角定位
    - TOPRIGHT: 右上角定位
    - BOTTOMLEFT: 左下角定位
    - BOTTOMRIGHT: 右下角定位
    - CENTER: 中心定位
    """
    TOPLEFT = 1
    TOPRIGHT = 2
    BOTTOMLEFT = 3
    BOTTOMRIGHT = 4
    CENTER = 5

    @staticmethod
    def set_rect(rect: pygame.Rect, x: float, y: float, anchor: "Anchor") -> pygame.Rect:
        """
        根据锚点类型设置矩形的位置
        参数:
            rect: pygame.Rect对象，已设置好宽度和高度
            x: 目标位置的x坐标
            y: 目标位置的y坐标
            anchor: 锚点类型，决定矩形的哪个点对齐到(x,y)
        返回:
            设置好位置的pygame.Rect对象
        """
        if anchor == Anchor.TOPLEFT:
            rect.topleft = (int(x), int(y))
        elif anchor == Anchor.TOPRIGHT:
            rect.topright = (int(x), int(y))
        elif anchor == Anchor.BOTTOMLEFT:
            rect.bottomleft = (int(x), int(y))
        elif anchor == Anchor.BOTTOMRIGHT:
            rect.bottomright = (int(x), int(y))
        elif anchor == Anchor.CENTER:
            rect.center = (int(x), int(y))
        return rect


def load_image(game, img_name: str) -> pygame.Surface:
    """
    在游戏中加载指定名称的图片
    参数:
        game: 当前游戏实例
        img_name: 图片文件名（含后缀名）
    返回:
        加载成功返回pygame.Surface对象，失败返回None并打印错误信息
    """
    try:
        img_path = os.path.join(game.working_dir, "data", img_name)
        return pygame.image.load(img_path)
    except Exception as e:
        print(f"图片加载错误: {img_path}, 错误信息: {e}")
        return None


def map_coords_to_game_coords(map_x: int, map_y: int, map_rect: pygame.Rect) -> tuple:
    """
    将地图坐标转换为游戏窗口坐标
    参数:
        map_x: 地图上的x坐标
        map_y: 地图上的y坐标
        map_rect: 地图在游戏窗口上的位置矩形
    返回:
        转换后的游戏窗口坐标(x, y)
    """
    return map_x + map_rect.x, map_y + map_rect.y


def get_motion_angle(x1: float, y1: float, x2: float, y2: float) -> int:
    """
    计算从起点到终点的运动方向角度
    参数:
        x1, y1: 起点坐标
        x2, y2: 终点坐标
    返回:
        最接近的8个方向角度之一 (0, 45, 90, 135, 180, -45, -90, -135)
    说明:
        游戏窗口坐标系原点在左上角，x轴向右，y轴向下。
        本函数将计算结果转换为传统坐标系（y轴向上）的角度，更符合直觉。
        返回的角度用于确定角色动画的朝向。
    """
    theta = math.atan2(y2 - y1, x2 - x1)
    theta = -theta

    angle_ranges = [
        (-math.pi / 8, math.pi / 8, 0),
        (math.pi / 8, math.pi * 3 / 8, 45),
        (math.pi * 3 / 8, math.pi * 5 / 8, 90),
        (math.pi * 5 / 8, math.pi * 7 / 8, 135),
        (math.pi * 7 / 8, math.pi, 180),
        (-math.pi, -math.pi * 7 / 8, 180),
        (-math.pi * 7 / 8, -math.pi * 5 / 8, -135),
        (-math.pi * 5 / 8, -math.pi * 3 / 8, -90),
        (-math.pi * 3 / 8, -math.pi / 8, -45)
    ]

    for lower, upper, angle in angle_ranges:
        if lower < theta <= upper:
            return angle
    return 0
