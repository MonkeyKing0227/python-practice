import math
import pygame
from utils import Anchor, get_motion_angle
from visual import DynamicMotionSet
from setting import GameSettings


class PlayerStats:
    """
    玩家属性配置类

    定义玩家的基础属性，包括最大血量等
    """

    MAX_HP = 100
    """玩家最大血量"""


class CharacterType:
    """
    角色类型枚举类

    定义游戏中所有角色的类型标识，便于统一管理和创建。

    类型列表:
    - TYPE1: 类型1角色，使用标准人类外观
    - TYPE2: 类型2角色
    """
    TYPE1 = 1
    TYPE2 = 2


class Character(DynamicMotionSet):
    """
    角色类，继承自动态动作集合类

    角色是游戏中的可控制单位，支持站立和行走两种基本状态，
    以及8个方向的移动。角色的移动由游戏主类控制，本类负责
    维护角色的状态和动画播放。

    属性:
        speed: 角色移动速度（像素/秒）
        distance_per_frame: 每帧移动的距离
        destination: 目标位置坐标
        delta_x, delta_y: 每帧在x和y方向的移动增量
        is_ending: 是否正在结束当前状态
    """

    def __init__(self, game, x: float, y: float, anchor: Anchor,
                 initial_state: tuple, params: list, speed: float):
        """
        初始化角色

        参数:
            game: 当前游戏实例
            x, y: 角色在屏幕上的初始位置坐标
            anchor: 锚点类型
            initial_state: 初始状态，格式为(状态名称, 方向角度)
            params: 状态配置列表，定义不同状态下的动画表现
            speed: 角色移动速度（像素/秒）
        """
        super().__init__(game, x, y, anchor, initial_state, params)
        self.speed = speed
        self.distance_per_frame = self.speed / self.game.settings.FPS
        self.max_hp = PlayerStats.MAX_HP
        self.hp = self.max_hp
        self.radius = 20
        self.hit_time = 0
        self.hit_duration = 500
        self.is_invincible = False
        self.attack_boost_end_time = 0

    def activate_attack_boost(self):
        """开启攻击强化；重复拾取时重置持续时间。"""
        self.attack_boost_end_time = (
            pygame.time.get_ticks() + self.game.settings.ATTACK_BOOST_DURATION
        )

    def get_attack_multiplier(self) -> int:
        """返回当前攻击倍率。"""
        if self.get_attack_boost_remaining() > 0:
            return self.game.settings.ATTACK_BOOST_MULTIPLIER
        return 1

    def get_attack_boost_remaining(self) -> int:
        """返回攻击强化剩余毫秒数。"""
        return max(0, self.attack_boost_end_time - pygame.time.get_ticks())

    def reset_position(self, x: float, y: float):
        """把玩家安全放到新关卡，并清除上一关遗留的移动状态。"""
        self.x = x
        self.y = y
        self.before_update = None
        self.after_update = None
        self.state_start = None
        self.state_end = None

        for name in ('destination', 'delta_x', 'delta_y', 'is_ending'):
            if hasattr(self, name):
                delattr(self, name)

        angle = self.state[1] if isinstance(self.state, tuple) else 90
        self.state = ('stand', angle)
        self.is_starting = True
        if self.rect is None:
            self.update()
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)

    @classmethod
    def create_character(cls, character_type: int, game) -> 'Character':
        """
        根据角色类型创建对应的角色实例

        参数:
            character_type: 角色类型标识，必须是CharacterType类中定义的类型
            game: 当前游戏实例

        返回:
            创建好的角色实例

        抛出:
            AssertionError: 当角色类型未定义时
        """
        if character_type == CharacterType.TYPE1:
            return cls._create_type1(game)
        elif character_type == CharacterType.TYPE2:
            return cls._create_type2(game)

        assert False, f"未定义的角色类型: {character_type}"

    @classmethod
    def _create_type1(cls, game) -> 'Character':
        """
        创建类型1的角色

        类型1角色使用标准的人类站立和行走动画，支持8个方向的移动。
        初始位置在屏幕中心，初始状态为90度站立（向上）。

        参数:
            game: 当前游戏实例

        返回:
            类型1角色实例
        """
        state_list = cls._build_character_type1_states()

        return cls(game, 400, 300, Anchor.CENTER,
                   initial_state=('stand', 90),
                   params=state_list,
                   speed=GameSettings.PLAYER_SPEED)

    @classmethod
    def _build_character_type1_states(cls) -> list:
        """
        构建类型1角色的状态配置列表

        为角色定义8个方向的站立和行走状态，每个方向对应一个静态站立动画
        和一个动态行走动画。行走动画使用4帧循环播放，帧间隔为200毫秒。

        每个方向使用独立的图像文件:
        - 站立图像: simple_human_stand_{angle}.png
        - 行走动画: simple_human_walk_{angle}.png

        返回:
            状态配置列表，包含16个状态（8个站立+8个行走）
        """
        directions = [0, 45, 90, 135, 180, -135, -45, -90]
        state_list = []

        for direction in directions:
            state_list.append({
                'state': ('stand', direction),
                'img': f'simple_human_stand_{direction}.png',
                'img_type': 'static',
                'alpha': True
            })

            state_list.append({
                'state': ('walk', direction),
                'img': f'simple_human_walk_{direction}.png',
                'img_type': 'dynamic',
                'rows': 1,
                'columns': 4,
                'repeat_count': 0,
                'frame_interval_time': 200,
                'alpha': True
            })

        return state_list

    @classmethod
    def _create_type2(cls, game) -> 'Character':
        """
        创建类型2的角色

        类型2角色支持8个方向的移动。
        初始位置在屏幕中心，初始状态为90度站立（向上）。

        参数:
            game: 当前游戏实例

        返回:
            类型2角色实例
        """
        state_list = cls._build_character_type2_states()

        return cls(game, 400, 300, Anchor.CENTER,
                   initial_state=('stand', 90),
                   params=state_list,
                   speed=GameSettings.PLAYER_SPEED)

    @classmethod
    def _build_character_type2_states(cls) -> list:
        """
        构建类型2角色的状态配置列表

        为角色定义8个方向的站立和行走状态。

        每个方向使用独立的图像文件:
        - 站立图像: second_human_stand_{angle}.png
        - 行走动画: second_human_walk_{angle}.png

        返回:
            状态配置列表，包含16个状态（8个站立+8个行走）
        """
        directions = [0, 45, 90, 135, 180, -135, -45, -90]
        state_list = []

        for direction in directions:
            state_list.append({
                'state': ('stand', direction),
                'img': f'second_human_stand_{direction}.png',
                'img_type': 'static',
                'alpha': True
            })

            state_list.append({
                'state': ('walk', direction),
                'img': f'second_human_walk_{direction}.png',
                'img_type': 'dynamic',
                'rows': 1,
                'columns': 4,
                'repeat_count': 0,
                'frame_interval_time': 200,
                'alpha': True
            })

        return state_list

    def move_to(self, target_x: float, target_y: float):
        """
        移动角色到指定位置

        计算从当前位置到目标位置的方向，设置角色的行走状态和移动参数。

        参数:
            target_x: 目标位置的x坐标
            target_y: 目标位置的y坐标
        """
        if (self.x, self.y) == (target_x, target_y):
            return

        motion_angle = get_motion_angle(self.x, self.y, target_x, target_y)
        new_state = ('walk', motion_angle)

        if self.state != new_state:
            if self.state_end:
                self.state_end(self)

            self.state = new_state
            self.is_starting = True
            self.after_update = self._update_position
            self.state_end = self._stop_moving

        self.destination = (target_x, target_y)
        theta = math.atan2(target_y - self.y, target_x - self.x)
        self.delta_x = self.speed * math.cos(theta) / self.game.settings.FPS
        self.delta_y = self.speed * math.sin(theta) / self.game.settings.FPS
        self.is_ending = False

    def _update_position(self, player):
        """
        更新角色位置（作为after_update回调函数）

        在每帧动画更新后调用，根据delta_x和delta_y移动角色位置，
        并处理到达目的地的逻辑。

        参数:
            player: 角色实例（即self）
        """
        new_x = player.x + player.delta_x
        new_y = player.y + player.delta_y

        if player._check_obstacle_collision(new_x, new_y):
            player.is_ending = True
            return

        distance_to_destination = math.sqrt(
            (player.destination[1] - new_y) ** 2 +
            (player.destination[0] - new_x) ** 2
        )

        if distance_to_destination < player.distance_per_frame:
            delta_x = player.destination[0] - player.x
            delta_y = player.destination[1] - player.y
            player.x, player.y = player.destination
        else:
            delta_x, delta_y = player.delta_x, player.delta_y
            player.x, player.y = new_x, new_y

        player.game.cur_scene.update_map(delta_x, delta_y)
        player.rect = Anchor.set_rect(player.rect, player.x, player.y, player.anchor)

        if (player.x, player.y) == player.destination:
            player.is_ending = True

    def _check_obstacle_collision(self,new_x:float, new_y:float)->bool:
        """
        检查角色是否与障碍物发生碰撞

        参数:
            new_x: 新位置的x坐标
            new_y: 新位置的y坐标

        返回:
            如果与障碍物发生碰撞则返回True，否则返回False
        """
        temp_rect = pygame.Rect(0.0, 0.0, self.rect.width, self.rect.height)
        temp_rect = Anchor.set_rect(temp_rect, new_x, new_y, self.anchor)
        temp_rect = temp_rect.inflate(-30, -30)
        for obstacle in self.game.cur_scene.obstacles:
            if temp_rect.colliderect(obstacle.rect):
                return True
        return False

    def _stop_moving(self, player):
        """
        停止角色移动（作为state_end回调函数）

        当角色到达目的地时调用，清理移动相关属性，
        并将状态切换为同一方向的站立状态。

        参数:
            player: 角色实例（即self）
        """
        player.before_update = None
        player.after_update = None
        player.state_start = None
        player.state_end = None

        del player.destination
        del player.delta_x
        del player.delta_y
        del player.is_ending

        setting = player.state_map[player.state]
        if 'frame' in setting:
            setting['frame'] = 0
        if 'play_count' in setting:
            setting['play_count'] = 0

        old_state = player.state
        player.state = ('stand', old_state[1])
        player.is_starting = True

    def take_damage(self, damage: int):
        """
        受到伤害

        参数：
            damage: 伤害值
        """
        if self.is_invincible:
            return

        self.hp -= damage
        self.hit_time = pygame.time.get_ticks()
        self.is_invincible = True

        if self.hp <= 0:
            self.hp = 0
            self.die()

    def die(self):
        """玩家死亡"""
        self.game.cur_scene.game_over()

    def update_invincible(self):
        """更新无敌状态"""
        if self.is_invincible:
            current_time = pygame.time.get_ticks()
            if current_time - self.hit_time >= self.hit_duration:
                self.is_invincible = False

    def draw(self, screen: pygame.Surface):
        """
        绘制角色

        参数：
            screen: 屏幕表面
        """
        if self.is_invincible:
            current_time = pygame.time.get_ticks()
            if (current_time - self.hit_time) // 100 % 2 == 0:
                screen.blit(self.image, self.rect)
        else:
            screen.blit(self.image, self.rect)
