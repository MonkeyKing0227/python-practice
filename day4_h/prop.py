from utils import Anchor
from visual import StaticImage


class PropType:
    """
    道具类型枚举类

    定义游戏中所有道具的类型标识，便于统一管理和创建。

    类型列表:
    - TYPE1: 类型1道具，价值10分
    - TYPE2: 类型2道具，价值5分
    """
    TYPE1 = 1
    TYPE2 = 2
    ATTACK_BOOST = 3


class Prop(StaticImage):
    """
    道具类，继承自静态图片类

    道具是游戏中玩家可以收集的物品，收集后会增加玩家的分数。
    每个道具具有固定的分数值，不同类型的道具对应不同的分数。

    属性:
        points: 道具的分数值
    """

    def __init__(self, game, image_name: str,
                 x: float = 0, y: float = 0,
                 anchor: Anchor = Anchor.TOPLEFT,
                 show_size: tuple = None, alpha: bool = False,
                 colorkey: tuple = None, points: int = 10):
        """
        初始化道具

        参数:
            game: 当前游戏实例
            image_name: 道具图片文件名
            x, y: 道具在屏幕上的位置坐标
            anchor: 锚点类型
            show_size: 显示尺寸（宽, 高）
            alpha: 是否启用透明通道
            colorkey: 透明颜色键
            points: 收集道具后获得的分数，默认为10分
        """
        super().__init__(game, image_name, x, y, anchor, show_size, alpha, colorkey)
        self.points = points

    @classmethod
    def create_prop(cls, prop_type: int, game, x: float, y: float) -> 'Prop':
        """
        根据道具类型创建对应的道具实例

        参数:
            prop_type: 道具类型标识，必须是PropType类中定义的类型
            game: 当前游戏实例
            x, y: 道具在屏幕上的位置坐标

        返回:
            创建好的道具实例

        抛出:
            AssertionError: 当道具类型未定义时
        """
        if prop_type == PropType.TYPE1:
            return cls._create_type1(game, x, y)
        elif prop_type == PropType.TYPE2:
            return cls._create_type2(game, x, y)
        elif prop_type == PropType.ATTACK_BOOST:
            prop = cls._create_attack_boost(game, x, y)
            prop.prop_type = PropType.ATTACK_BOOST
            return prop

        assert False, f"未定义的道具类型: {prop_type}"

    @classmethod
    def _create_type1(cls, game, x: float, y: float) -> 'Prop':
        """
        创建类型1的道具

        类型1道具使用prop1.png图片，尺寸为50x50，中心点定位，
        启用透明通道，收集后获得10分。

        参数:
            game: 当前游戏实例
            x, y: 道具在屏幕上的位置坐标

        返回:
            类型1道具实例
        """
        return cls(game, 'prop1.png', x, y, Anchor.CENTER,
                   show_size=(50, 50), alpha=True, points=10)

    @classmethod
    def _create_type2(cls, game, x: float, y: float) -> 'Prop':
        """
        创建类型2的道具

        类型2道具使用prop2.png图片，尺寸为50x50，中心点定位，
        启用透明通道，收集后获得5分。

        参数:
            game: 当前游戏实例
            x, y: 道具在屏幕上的位置坐标

        返回:
            类型2道具实例
        """
        return cls(game, 'prop2.png', x, y, Anchor.CENTER,
                   show_size=(50, 50), alpha=True, points=5)

    @classmethod
    def _create_attack_boost(cls, game, x: float, y: float) -> 'Prop':
        """创建攻击强化药水；药水本身不增加分数。"""
        return cls(game, 'attack_boost.png', x, y, Anchor.CENTER,
                   show_size=(50, 50), alpha=True, points=0)
