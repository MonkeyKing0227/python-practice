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

        self.target = None

        self.last_attack_time = 0
        self.attack_interval = self.base_attack_interval

        self.hit_time = 0
        self.hit_duration = 300

    def _configure_by_type(self):
        """根据怪物类型配置属性"""
        if self.monster_type == MonsterType.SLIME:
            self.max_hp = 20
            self.speed = 50
            self.attack_damage = 10
            self.base_attack_interval = 1500
            self.radius = 25
            self.image_name = 'slime.png'
        elif self.monster_type == MonsterType.GOBLIN:
            self.max_hp = 40
            self.speed = 80
            self.attack_damage = 15
            self.base_attack_interval = 1200
            self.radius = 30
            self.image_name = 'goblin.png'
        elif self.monster_type == MonsterType.ORC:
            self.max_hp = 80
            self.speed = 60
            self.attack_damage = 25
            self.base_attack_interval = 2000
            self.radius = 40
            self.image_name = 'orc.png'
        else:
            self.max_hp = 30
            self.speed = 60
            self.attack_damage = 10
            self.base_attack_interval = 1500
            self.radius = 30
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
        """更新怪物位置（追踪玩家）"""
        if self.target is None:
            return

        target_x, target_y = self.target.x, self.target.y
        dx = target_x - self.x
        dy = target_y - self.y

        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance > self.radius * 2:
            move_speed = self.speed * delta_time

            if distance > move_speed:
                self.x += (dx / distance) * move_speed
                self.y += (dy / distance) * move_speed
            else:
                self.x = target_x - (dx / distance) * self.radius * 1.5
                self.y = target_y - (dy / distance) * self.radius * 1.5

            self.rect.center = (self.x, self.y)

    def _check_attack(self):
        """检测是否可以攻击玩家"""
        current_time = pygame.time.get_ticks()
        if current_time - self.last_attack_time < self.attack_interval:
            return

        target_x, target_y = self.target.x, self.target.y
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance <= self.radius + self.target.radius:
            self._attack()

    def _attack(self):
        """执行攻击"""
        self.last_attack_time = pygame.time.get_ticks()

        self._show_attack_effect()

        if hasattr(self.target, 'take_damage'):
            self.target.take_damage(self.attack_damage)

    def _show_attack_effect(self):
        """显示攻击特效"""
        effect = pygame.sprite.Sprite()
        effect.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.circle(effect.image, (255, 100, 0, 150), (20, 20), 20)
        effect.rect = effect.image.get_rect()
        effect.rect.center = (self.x, self.y)
        effect.x = self.x
        effect.y = self.y
        effect.anchor = None
        effect.lifetime = 200
        effect.create_time = pygame.time.get_ticks()

        self.game.cur_scene.effects.add(effect)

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
