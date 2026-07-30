"""
怪物类模块

定义游戏中的怪物类型和行为。
怪物会追踪玩家并攻击玩家，造成伤害。
"""

import pygame
import math
import os

from utils import Anchor, get_motion_angle
from visual import DynamicMotionSet
from setting import GameSettings


class MonsterType:
    """怪物类型枚举类"""

    SLIME = 0
    """史莱姆：低血量、低移动速度、低伤害"""

    GOBLIN = 1
    """哥布林：中等血量、中等移动速度、中等伤害"""

    ORC = 2
    """兽人：高血量、高移动速度、高伤害"""


class MonsterAttackEffect(pygame.sprite.Sprite):
    """根据怪物类型绘制的短暂动态攻击特效。"""

    def __init__(self, monster_type: int, x: float, y: float):
        super().__init__()
        self.monster_type = monster_type
        self.x = x
        self.y = y
        self.anchor = None
        self.create_time = pygame.time.get_ticks()
        self.lifetime = 420
        self.image = pygame.Surface((110, 110), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.update()

    def update(self):
        """按存活时间刷新特效的尺寸和透明度。"""
        elapsed = pygame.time.get_ticks() - self.create_time
        progress = min(1.0, elapsed / self.lifetime)
        if progress >= 1.0:
            self.kill()
            return

        self.image.fill((0, 0, 0, 0))
        alpha = int(255 * (1.0 - progress))
        center = (55, 55)

        if self.monster_type == MonsterType.SLIME:
            radius = int(16 + 30 * progress)
            pygame.draw.circle(self.image, (80, 255, 120, alpha),
                               center, radius, 5)
            for angle in range(0, 360, 60):
                distance = 18 + 25 * progress
                px = int(center[0] + math.cos(math.radians(angle)) * distance)
                py = int(center[1] + math.sin(math.radians(angle)) * distance)
                pygame.draw.circle(self.image, (170, 255, 90, alpha),
                                   (px, py), 4)
        elif self.monster_type == MonsterType.GOBLIN:
            sweep = int(20 + 50 * progress)
            outer = pygame.Rect(10, 10, 90, 90)
            inner = pygame.Rect(20, 20, 70, 70)
            start = math.radians(200 - sweep)
            end = math.radians(200 + sweep)
            pygame.draw.arc(self.image, (255, 210, 60, alpha),
                            outer, start, end, 7)
            pygame.draw.arc(self.image, (255, 110, 30, alpha),
                            inner, start + 0.2, end + 0.2, 4)
        else:
            radius = int(18 + 35 * progress)
            pygame.draw.circle(self.image, (255, 70, 40, alpha),
                               center, radius, 7)
            pygame.draw.circle(self.image, (255, 180, 50, alpha),
                               center, max(6, radius // 2), 3)
            for angle in range(45, 360, 90):
                distance = 20 + 32 * progress
                px = int(center[0] + math.cos(math.radians(angle)) * distance)
                py = int(center[1] + math.sin(math.radians(angle)) * distance)
                pygame.draw.rect(self.image, (120, 90, 70, alpha),
                                 (px - 4, py - 4, 8, 8))

        self.rect = self.image.get_rect(center=(self.x, self.y))


class Monster(pygame.sprite.Sprite):
    """
    怪物基类

    怪物会自动追踪玩家并进行攻击，
    包含血量、伤害、移动速度等属性。
    """

    def __init__(self, game, monster_type: int, x: float = 0, y: float = 0):
        """
        初始化怪物

        参数：
            game: 游戏主对象
            monster_type: 怪物类型
            x: 初始x坐标
            y: 初始y坐标
        """
        super().__init__()

        self.game = game
        self.monster_type = monster_type

        self._configure_by_type()
        self._load_images()

        self.image = self._idle_image
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.x = x
        self.y = y
        self.spawn_x = x
        self.spawn_y = y
        self.is_returning = False

        self.target = None

        self.last_attack_time = 0
        self.attack_interval = self.base_attack_interval

        self.hit_time = 0
        self.hit_duration = 300
        self.is_targeted = False
        self.score_value = {
            MonsterType.SLIME: 10,
            MonsterType.GOBLIN: 20,
            MonsterType.ORC: 30,
        }.get(monster_type, 10)
        self.defeated = False
        self.score_claimed = False

    def _configure_by_type(self):
        """根据怪物类型配置属性"""
        if self.monster_type == MonsterType.SLIME:
            self.max_hp = 20
            self.speed = 50
            self.attack_damage = 10
            self.base_attack_interval = 1500
            self.radius = 25
            self.alert_range = 120
            self.leash_range = 220
            self.attack_range_bonus = 0
            self.image_name = 'slime.png'
        elif self.monster_type == MonsterType.GOBLIN:
            self.max_hp = 40
            self.speed = 80
            self.attack_damage = 15
            self.base_attack_interval = 1200
            self.radius = 30
            self.alert_range = 260
            self.leash_range = 400
            self.attack_range_bonus = 5
            self.image_name = 'goblin.png'
        elif self.monster_type == MonsterType.ORC:
            self.max_hp = 80
            self.speed = 60
            self.attack_damage = 25
            self.base_attack_interval = 2000
            self.radius = 40
            self.alert_range = 180
            self.leash_range = 280
            self.attack_range_bonus = 20
            self.image_name = 'orc.png'
        else:
            self.max_hp = 30
            self.speed = 60
            self.attack_damage = 10
            self.base_attack_interval = 1500
            self.radius = 30
            self.alert_range = 150
            self.leash_range = 250
            self.attack_range_bonus = 0
            self.image_name = 'slime.png'

        self.hp = self.max_hp

    def _load_images(self):
        """加载怪物图像"""
        data_path = os.path.join(self.game.working_dir, 'data')
        image_path = os.path.join(data_path, self.image_name)

        try:
            self._idle_image = pygame.image.load(image_path).convert_alpha()
        except Exception:
            self._idle_image = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.circle(self._idle_image, (255, 0, 0), (25, 25), 25)

        self._hit_image = self._create_hit_image()

    def _create_hit_image(self):
        """创建受伤状态图像（变红）"""
        hit_image = self._idle_image.copy()
        hit_image.fill((255, 0, 0, 100), special_flags=pygame.BLEND_RGBA_ADD)
        return hit_image

    def set_target(self, target):
        """设置追踪目标"""
        self.target = target

    def update(self, delta_time: float):
        """
        更新怪物状态

        参数：
            delta_time: 时间增量（秒）
        """
        self._update_position(delta_time)
        self._update_image()

        if self.target:
            self._check_attack()

    def _update_position(self, delta_time: float):
        """在警戒范围内追踪玩家，越界后返回出生点。"""
        if self.target is None:
            return

        target_distance = math.hypot(
            self.target.x - self.x, self.target.y - self.y
        )
        home_distance = math.hypot(
            self.spawn_x - self.x, self.spawn_y - self.y
        )

        if self.is_returning:
            if home_distance <= 3:
                self.x = self.spawn_x
                self.y = self.spawn_y
                self.is_returning = False
            else:
                self._move_towards(self.spawn_x, self.spawn_y, delta_time)
        elif home_distance >= self.leash_range:
            self.is_returning = True
            self._move_towards(self.spawn_x, self.spawn_y, delta_time)
        elif target_distance <= self.alert_range:
            stop_distance = (self.radius + self.target.radius +
                             self.attack_range_bonus)
            if target_distance > stop_distance:
                self._move_towards(
                    self.target.x, self.target.y, delta_time,
                    stop_distance
                )

        self.rect.center = (round(self.x), round(self.y))

    def _move_towards(self, target_x: float, target_y: float,
                      delta_time: float, stop_distance: float = 0):
        """向指定坐标移动，并保留指定的停止距离。"""
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)
        if distance <= stop_distance or distance == 0:
            return

        move_distance = min(self.speed * delta_time,
                            distance - stop_distance)
        self.x += dx / distance * move_distance
        self.y += dy / distance * move_distance

    def _check_attack(self):
        """检测是否可以攻击玩家"""
        if self.is_returning:
            return

        current_time = pygame.time.get_ticks()
        if current_time - self.last_attack_time < self.attack_interval:
            return

        target_x, target_y = self.target.x, self.target.y
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        attack_range = (self.radius + self.target.radius +
                        self.attack_range_bonus)
        home_distance = math.hypot(
            self.spawn_x - self.x, self.spawn_y - self.y
        )
        if (distance <= attack_range and
                home_distance < self.leash_range):
            self._attack()

    def _attack(self):
        """执行攻击"""
        self.last_attack_time = pygame.time.get_ticks()

        # 先把特效加入当前关卡，再扣除玩家血量。
        # 如果这次攻击致命，take_damage 会立即切换到失败场景。
        self._show_attack_effect()

        if hasattr(self.target, 'take_damage'):
            self.target.take_damage(self.attack_damage)

    def _show_attack_effect(self):
        """显示与怪物类型对应的动态攻击特效。"""
        scene = self.game.cur_scene
        if not hasattr(scene, 'effects'):
            return

        effect_x = (self.x + self.target.x) / 2
        effect_y = (self.y + self.target.y) / 2
        effect = MonsterAttackEffect(
            self.monster_type, effect_x, effect_y
        )
        scene.effects.add(effect)

    def take_damage(self, damage: int):
        """
        怪物受伤

        参数：
            damage: 伤害值
        """
        self.hp -= damage
        self.hit_time = pygame.time.get_ticks()

        if self.hp <= 0:
            self.hp = 0
            self.die()

    def die(self):
        """怪物死亡"""
        self.defeated = True
        self.kill()

    def _update_image(self):
        """更新显示图像"""
        current_time = pygame.time.get_ticks()

        if current_time - self.hit_time < self.hit_duration:
            self.image = self._hit_image
        else:
            self.image = self._idle_image

    def draw(self, screen: pygame.Surface):
        """
        绘制怪物

        参数：
            screen: 屏幕表面
        """
        screen.blit(self.image, self.rect)
        if self.is_targeted:
            pygame.draw.rect(screen, (255, 255, 0), self.rect, 3)
        self._draw_hp_bar(screen)

    def _draw_hp_bar(self, screen: pygame.Surface):
        """绘制怪物血条"""
        hp_ratio = self.hp / self.max_hp
        bar_width = 40
        bar_height = 6
        bar_x = self.rect.centerx - bar_width // 2
        bar_y = self.rect.top - 12

        pygame.draw.rect(screen, (50, 50, 50),
                         (bar_x, bar_y, bar_width, bar_height))

        hp_color = ((0, 255, 0) if hp_ratio > 0.5 else
                    (255, 255, 0) if hp_ratio > 0.25 else
                    (255, 0, 0))
        pygame.draw.rect(screen, hp_color,
                         (bar_x, bar_y, bar_width * hp_ratio, bar_height))
