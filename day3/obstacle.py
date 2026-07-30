"""
障碍物类模块
"""

"""
定义游戏中玩家无法穿越的障碍物对象 包括：
- 障碍物类型枚举
- 障碍物基类
- 障碍物工厂方法

障碍物是游戏地图上的静态物体 玩家在移动时会与之发生碰撞并被阻挡
"""

from utils import Anchor
from visual import StaticImage


class ObstacleType:
    """
    障碍物类型枚举类

    定义游戏中所有障碍物的类型标识 便于统一管理和创建。

    类型列表：
    - ROCK 岩石障碍物
    - TREE 树木障碍物
    - BUSH 灌木障碍物
    - WALL 墙壁障碍物
    """

    ROCK = 1
    TREE = 2
    BUSH = 3
    WALL = 4


class Obstacle(StaticImage):
    """
    障碍物类 继承自静态图片类

    障碍物是游戏中玩家无法穿越的静态物体
    玩家在移动时会与障碍物发生碰撞检测 如果碰撞则停止移动

    属性：
        obstacle_type: 障碍物类型标识
    """

    def __init__(self, game, image_name: str,
                 x: float = 0, y: float = 0,
                 anchor: Anchor = Anchor.TOPLEFT,
                 show_size: tuple = None, alpha: bool = False,
                 colorkey: tuple = None, obstacle_type: int = 1):
        """
        初始化障碍物

        参数:
            game: 当前游戏实例
            image_name: 障碍物图片文件名
            x: float = 0, y: float = 0
            anchor: Anchor = Anchor.TOPLEFT
            show_size: tuple = None, alpha: bool = False
            colorkey: tuple = None, obstacle_type: int = 1
            obstacle_type: 障碍物类型标识
        """
        super().__init__(game, image_name, x, y, anchor, show_size, alpha, colorkey)
        self.obstacle_type = obstacle_type

    @classmethod
    def create_obstacle(cls, obstacle_type: int, game, x: float, y: float) -> 'Obstacle':
        """
        根据障碍物类型创建对应的障碍物实例

        参数:
            obstacle_type: 障碍物类型标识 必须是ObstacleType类中定义的类型
            game: 当前游戏实例
            x: float = 0, y: float = 0

        返回:
            创建好的障碍物实例

        抛出:
            AssertionError: 当障碍物类型未定义时
        """
        if obstacle_type == ObstacleType.ROCK:
            return cls.create_rock(game, x, y)
        elif obstacle_type == ObstacleType.TREE:
            return cls.create_tree(game, x, y)
        elif obstacle_type == ObstacleType.BUSH:
            return cls.create_bush(game, x, y)
        elif obstacle_type == ObstacleType.WALL:
            return cls.create_wall(game, x, y)
        assert False, f'未定义的障碍物类型: {obstacle_type}'

    @classmethod
    def create_rock(cls, game, x: float, y: float) -> 'Obstacle':
        """创建岩石障碍物
        岩石使用rock.png图片 尺寸为60x60 中心点定位
        启用透明通道

        参数:
            game: 当前游戏实例
            x: float, y: float 障碍物在屏幕上的位置坐标

        返回:
            岩石障碍物实例
        """
        return cls(game, 'rock.png', x, y, Anchor.CENTER,
                   show_size=(60, 60), alpha=True,
                   obstacle_type=ObstacleType.ROCK)

    @classmethod
    def create_tree(cls, game, x: float, y: float) -> 'Obstacle':
        """创建树木障碍物
        树木使用tree.png图片 尺寸为80x100 中心点定位
        启用透明通道

        参数:
            game: 当前游戏实例
            x: float, y: float 障碍物在屏幕上的位置坐标

        返回:
            树木障碍物实例
        """
        return cls(game, 'tree.png', x, y, Anchor.CENTER,
                   show_size=(80, 100), alpha=True,
                   obstacle_type=ObstacleType.TREE)

    @classmethod
    def create_bush(cls, game, x: float, y: float) -> 'Obstacle':
        """创建灌木障碍物
        灌木使用bush.png图片 尺寸为50x50 中心点定位
        启用透明通道

        参数:
            game: 当前游戏实例
            x: float, y: float 障碍物在屏幕上的位置坐标

        返回:
            灌木障碍物实例
        """
        return cls(game, 'bush.png', x, y, Anchor.CENTER,
                   show_size=(50, 50), alpha=True,
                   obstacle_type=ObstacleType.BUSH)

    @classmethod
    def create_wall(cls, game, x: float, y: float) -> 'Obstacle':
        """创建墙壁障碍物
        墙壁使用wall.png图片 尺寸为100x60 中心点定位
        启用透明通道

        参数:
            game: 当前游戏实例
            x: float, y: float 障碍物在屏幕上的位置坐标

        返回:
            墙壁障碍物实例
        """
        return cls(game, 'wall.png', x, y, Anchor.CENTER,
                   show_size=(100, 60), alpha=True,
                   obstacle_type=ObstacleType.WALL)