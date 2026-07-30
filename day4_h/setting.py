class GameSettings:
    """
    游戏配置类，负责管理游戏的所有配置参数
    该类采用单例模式，确保全局只有一个配置实例，避免配置参数不一致的问题
    所有配置参数通过类属性定义，提供清晰的参数管理界面
    """
    # 屏幕配置
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    BACKGROUND_COLOR = (0, 0, 0)

    # 帧率配置
    FPS = 60

    # 游戏配置
    TOTAL_LEVELS = 2

    # 字体配置
    DEFAULT_FONT_NAME = "方正粗黑宋简体"
    DEFAULT_FONT_SIZE = 20
    DEFAULT_TEXT_COLOR = (0, 0, 255)

    # 玩家配置
    PLAYER_SPEED = 120
    PLAYER_ATTACK_RANGE = 150
    PLAYER_MONSTER_DAMAGE = 15
    PLAYER_OBSTACLE_DAMAGE = 10
    ATTACK_BOOST_DURATION = 8000
    ATTACK_BOOST_MULTIPLIER = 2
    DEFAULT_AUDIO_VOLUME = 60

    # 关卡配置
    LEVEL_1_TIME_ALLOWED = 45
    LEVEL_1_MIN_SCORE = 60
    LEVEL_2_TIME_ALLOWED = 60
    LEVEL_2_MIN_SCORE = 100
