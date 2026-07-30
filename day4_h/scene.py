import math

import pygame
from utils import Anchor, map_coords_to_game_coords, GameState
from visual import (StaticImage, DynamicImage, Button, SimpleText, HpBar,
                    Checkbox, Slider, SettingBackground)
from prop import Prop, PropType
from character import Character
from obstacle import Obstacle
from monster import Monster, MonsterType


class Scene:
    """
    场景基类，所有游戏场景的父类
    提供统一的场景管理接口，包括视觉单元管理、绘制和更新。
    每个场景包含一个精灵组，用于管理场景中的所有视觉元素。

    属性:
        game: 当前游戏实例
        visual_units: 场景中的视觉单元精灵组
    """
    def __init__(self, game):
        """
        初始化场景
        参数:
            game: 当前游戏实例
        """
        self.game = game
        self.visual_units = pygame.sprite.Group()

    def draw(self):
        """绘制场景到游戏屏幕"""
        self.visual_units.draw(self.game.screen)

    def update(self):
        """更新场景中的所有视觉元素"""
        self.visual_units.update()

    def check_mouse_event(self, event: pygame.event.Event):
        """
        响应鼠标事件
        遍历场景中的所有视觉单元，让它们各自处理鼠标事件。
        参数:
            event: pygame事件对象
        """
        for visual_unit in self.visual_units:
            visual_unit.check_mouse_event(event)


class WelcomeScene(Scene):
    """
    欢迎场景类，游戏的初始界面
    显示游戏标题背景、动态爆炸效果和两个按钮：
    - 进入游戏：跳转到玩家选择场景
    - 游戏设置：跳转到游戏设置场景（尚未实现）
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化欢迎场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        """初始化场景中的视觉元素"""
        self.visual_units.add(
            StaticImage(self.game, "welcome.jpg", 0, 0, Anchor.TOPLEFT),
            DynamicImage(self.game, "explosion.png", 4, 8, None,
                         150, 200, Anchor.CENTER, (200, 200),
                         alpha=True, repeat=True),
            DynamicImage(self.game, "explosion.png", 4, 8, None,
                         650, 200, Anchor.CENTER, (200, 200),
                         alpha=True, repeat=True),
            Button(self.game, 400, 500, Anchor.CENTER, "进入游戏",
                   size="text", button_clicked=self._enter_game,
                   text_color=(255, 255, 0), font_size=30),
            Button(self.game, 800, 0, Anchor.TOPRIGHT, "游戏设置",
                   size="text", button_clicked=self._game_setting,
                   text_color=(255, 255, 0), font_size=30)
        )

    def _enter_game(self, game):
        """
        处理进入游戏按钮点击事件
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = PlayerSelectionScene(game)
        game.game_state = GameState.PLAYER_SELECTION

    def _game_setting(self, game):
        """
        处理游戏设置按钮点击事件
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = GameSettingScene(game)
        game.game_state = GameState.GAME_SETTING


class PlayerSelectionScene(Scene):
    """
    玩家选择场景类
    显示玩家选择界面，允许玩家选择不同类型的角色。
    已实现类型1和类型2角色的选择。
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化玩家选择场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        """初始化场景中的视觉元素"""
        self.visual_units.add(
            StaticImage(self.game, "player_selection.jpg", 0, 0, Anchor.TOPLEFT),
            Button(self.game, 250, 300, Anchor.CENTER, "",
                   size=(200, 200), button_clicked=self._select_player1,
                   bg_img="simple_human_stand_-90.png", alpha=True),
            Button(self.game, 550, 300, Anchor.CENTER, "",
                   size=(200, 200), button_clicked=self._select_player2,
                   bg_img="second_human_stand_-90.png", alpha=True),
            Button(self.game, 800, 600, Anchor.BOTTOMRIGHT, "地狱修罗",
                   size="text", button_clicked=self._xiu_luo,
                   text_color=(255, 255, 0), font_size=30)
        )

    def _select_player1(self, game):
        """
        处理选择类型1玩家按钮点击事件
        创建类型1角色作为玩家，并跳转到关卡选择场景。
        参数:
            game: 当前游戏实例
        """
        game.player = Character.create_character(1, game)
        game.cur_scene = LevelSelectionScene(game)
        game.game_state = GameState.LEVEL_SELECTION

    def _select_player2(self, game):
        """
        处理选择类型2玩家按钮点击事件
        创建类型2角色作为玩家，并跳转到关卡选择场景。
        参数:
            game: 当前游戏实例
        """
        game.player = Character.create_character(2, game)
        game.cur_scene = LevelSelectionScene(game)
        game.game_state = GameState.LEVEL_SELECTION

    def _xiu_luo(self, game):
        """
        处理地狱修罗按钮点击事件
        跳转到地狱修罗场景（彩蛋场景）。
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = XiuLuoScene(game)
        game.game_state = GameState.PLAYER_SELECTION


class LevelSelectionScene(Scene):
    """
    关卡选择场景类
    显示关卡选择界面，允许玩家选择不同的关卡。
    已实现第一关和第二关的选择。
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化关卡选择场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        """初始化场景中的视觉元素"""
        self.visual_units.add(
            StaticImage(self.game, "level_selection.jpg", 0, 0, Anchor.TOPLEFT),
            Button(self.game, 250, 300, Anchor.CENTER, "",
                   size=(200, 200), button_clicked=self._select_level1,
                   bg_img="level1.jpg", alpha=True),
            Button(self.game, 550, 300, Anchor.CENTER, "",
                   size=(200, 200), button_clicked=self._select_level2,
                   bg_img="level2.jpg", alpha=True)
        )

    def _select_level1(self, game):
        """
        处理选择第一关按钮点击事件
        创建第一关场景，并开始游戏。
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = LevelScene(game, 1)
        game.game_state = GameState.LEVEL_PLAYING

    def _select_level2(self, game):
        """
        处理选择第二关按钮点击事件
        创建第二关场景，并开始游戏。
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = LevelScene(game, 2)
        game.game_state = GameState.LEVEL_PLAYING


class LevelScene(Scene):
    """
    关卡场景类，游戏的核心玩法场景
    显示游戏地图、玩家、道具和UI元素（分数、时间）。
    负责处理玩家与道具的碰撞检测、分数计算和游戏结束逻辑。

    属性:
        index: 关卡序号
        level_map: 关卡地图图片
        effects: 特效精灵组
        score: 当前分数
        min_score: 通关最低分数
        time_allowed: 允许的游戏时间（秒）
        start_time: 关卡开始时间
        score_board: 分数显示文本
        time_board: 时间显示文本
    """
    def __init__(self, game, index: int):
        """
        初始化关卡场景
        参数:
            game: 当前游戏实例
            index: 关卡序号
        """
        super().__init__(game)
        self.index = index
        self.effects = pygame.sprite.Group()
        self.monsters = pygame.sprite.Group()
        self.score = 0
        self._initialize_level()

    def _initialize_level(self):
        """初始化关卡的地图、道具、障碍物和UI元素"""
        if self.index == 1:
            self.level_map = self._get_level_map(1)
            self.time_allowed = self.game.settings.LEVEL_1_TIME_ALLOWED
            self.min_score = self.game.settings.LEVEL_1_MIN_SCORE
        elif self.index == 2:
            self.level_map = self._get_level_map(2)
            self.time_allowed = self.game.settings.LEVEL_2_TIME_ALLOWED
            self.min_score = self.game.settings.LEVEL_2_MIN_SCORE
        else:
            assert False, f"未实现的关卡: {self.index}"

        self.obstacles = pygame.sprite.Group()
        self.monsters = pygame.sprite.Group()
        self.effects = pygame.sprite.Group()
        self.start_time = pygame.time.get_ticks()
        self.score = 0

        if self.index == 1:
            self._add_props(self._get_props_config(1))
            self._add_obstacles(self._get_obstacles_config(1))
            self._add_monsters(self._get_monsters_config(1))
        elif self.index == 2:
            self._add_props(self._get_props_config(2))
            self._add_obstacles(self._get_obstacles_config(2))
            self._add_monsters(self._get_monsters_config(2))

        self._place_player_safely()
        self._initialize_ui()

    def _place_player_safely(self):
        """在屏幕中心附近寻找不与障碍物或怪物重叠的出生点。"""
        player = self.game.player
        if player.rect is None:
            player.update()

        width, height = player.rect.size
        margin_x = width // 2 + 10
        margin_y = height // 2 + 10
        center_x = self.game.settings.SCREEN_WIDTH // 2
        center_y = self.game.settings.SCREEN_HEIGHT // 2

        candidates = []
        for y in range(margin_y,
                       self.game.settings.SCREEN_HEIGHT - margin_y + 1, 40):
            for x in range(margin_x,
                           self.game.settings.SCREEN_WIDTH - margin_x + 1, 40):
                candidates.append((x, y))
        candidates.append((center_x, center_y))
        candidates.sort(key=lambda point: (
            (point[0] - center_x) ** 2 + (point[1] - center_y) ** 2,
            point[1], point[0]
        ))

        for x, y in candidates:
            player_rect = pygame.Rect(0, 0, width, height)
            player_rect = Anchor.set_rect(player_rect, x, y, player.anchor)
            # 出生点不仅不能重叠，还要与障碍物保留移动余量，
            # 避免玩家虽然位于窄缝中却无法迈出第一步。
            collision_rect = player_rect.inflate(50, 50)
            blocked_by_obstacle = any(
                collision_rect.colliderect(obstacle.rect)
                for obstacle in self.obstacles
            )
            blocked_by_monster = any(
                player_rect.colliderect(monster.rect.inflate(20, 20))
                for monster in self.monsters
            )
            if not blocked_by_obstacle and not blocked_by_monster:
                player.reset_position(x, y)
                return

        raise RuntimeError("当前关卡没有可用的玩家安全出生点")

    def _get_level_map(self, level_index: int) -> StaticImage:
        """
        获取指定关卡的地图图片
        参数:
            level_index: 关卡序号
        返回:
            关卡地图静态图片对象
        """
        if level_index == 1:
            return StaticImage(self.game, "level1.jpg", 400, 300, Anchor.CENTER)
        elif level_index == 2:
            return StaticImage(self.game, "level2.jpg", 400, 300, Anchor.CENTER)
        assert False, f"未定义的关卡地图: {level_index}"

    def _get_props_config(self, level_index: int) -> list:
        """
        获取指定关卡的道具配置
        参数:
            level_index: 关卡序号
        返回:
            道具配置列表，每个元素包含相对坐标和道具类型
        """
        if level_index == 1:
            return [
                [0.03, 0.07, 1], [0.5, 0.8, 2], [0.17, 0.23, 1],
                [0.25, 0.34, 1], [0.42, 0.56, 1], [0.21, 0.08, 2],
                [0.82, 0.41, 2], [0.47, 0.66, 2], [0.25, 0.89, 2],
                [0.77, 0.25, 1],
                [0.36, 0.18, PropType.ATTACK_BOOST],
                [0.68, 0.72, PropType.ATTACK_BOOST]
            ]
        elif level_index == 2:
            return [
                [0.2, 0.2, 1], [0.8, 0.2, 1], [0.2, 0.8, 1],
                [0.8, 0.8, 1], [0.5, 0.25, 2], [0.5, 0.75, 2],
                [0.3, 0.4, 1], [0.7, 0.4, 1], [0.3, 0.6, 1],
                [0.7, 0.6, 1], [0.42, 0.44, 2], [0.58, 0.44, 2],
                [0.45, 0.3, 1], [0.55, 0.3, 1], [0.45, 0.7, 1],
                [0.55, 0.7, 1], [0.25, 0.56, 2], [0.75, 0.56, 2],
                [0.38, 0.22, PropType.ATTACK_BOOST],
                [0.62, 0.78, PropType.ATTACK_BOOST]
            ]
        assert False, f"未定义的关卡道具: {level_index}"

    def _get_obstacles_config(self, level_index: int) -> list:
        """
        获取指定关卡的障碍物配置
        参数:
            level_index: 关卡序号
        返回:
            障碍物配置列表，每个元素包含相对坐标和障碍物类型
        """
        if level_index == 1:
            return [
                [0.15, 0.15, 2], [0.35, 0.25, 1], [0.65, 0.35, 2],
                [0.85, 0.5, 1], [0.2, 0.55, 3], [0.5, 0.4, 4],
                [0.7, 0.65, 2], [0.3, 0.75, 1], [0.6, 0.85, 3],
                [0.1, 0.8, 2],[0.9, 0.2, 4],[0.45,0.1,1]
            ]
        elif level_index == 2:
            return [
                [0.3, 0.2, 1], [0.7, 0.2, 1], [0.3, 0.8, 1],
                [0.7, 0.8, 1], [0.15, 0.4, 2], [0.85, 0.4, 2],
                [0.15, 0.6, 2], [0.85, 0.6, 2], [0.4, 0.5, 4],
                [0.6, 0.5, 4], [0.25, 0.5, 3], [0.75, 0.5, 3],
                [0.5, 0.35, 2], [0.5, 0.65, 2], [0.1, 0.25, 1],
                [0.9, 0.25, 1], [0.1, 0.75, 1], [0.9, 0.75, 1]
            ]
        assert False, f"未定义的关卡障碍物: {level_index}"

    def _get_monsters_config(self, level_index: int) -> list:
        """
        获取指定关卡的怪物配置。

        每项依次表示相对横坐标、相对纵坐标和怪物类型。
        """
        if level_index == 1:
            return [
                [0.1, 0.1, MonsterType.SLIME],
                [0.8, 0.15, MonsterType.GOBLIN],
                [0.85, 0.85, MonsterType.SLIME],
                [0.15, 0.1, MonsterType.GOBLIN],
                [0.5, 0.9, MonsterType.SLIME],
                [0.25, 0.35, MonsterType.ORC]
            ]
        elif level_index == 2:
            return [
                [0.25, 0.25, MonsterType.GOBLIN],
                [0.75, 0.25, MonsterType.GOBLIN],
                [0.3, 0.75, MonsterType.ORC],
                [0.7, 0.75, MonsterType.ORC],
                [0.5, 0.4, MonsterType.SLIME],
                [0.5, 0.6, MonsterType.SLIME]
            ]
        assert False, f"未定义的关卡怪物: {level_index}"

    def _add_props(self, props_config: list):
        """
        根据道具配置添加道具到场景中
        参数:
            props_config: 道具配置列表
        """
        map_rect = self.level_map.rect
        for prop_data in props_config:
            rel_x, rel_y, prop_type = prop_data
            abs_x = int(rel_x * map_rect.width)
            abs_y = int(rel_y * map_rect.height)
            x, y = map_coords_to_game_coords(abs_x, abs_y, map_rect)
            self.visual_units.add(Prop.create_prop(prop_type, self.game, x, y))

    def _add_obstacles(self, obstacles_config: list):
        """
        根据障碍物配置添加障碍物到场景中
        参数:
            obstacles_config: 障碍物配置列表
        """
        map_rect = self.level_map.rect
        for obstacle_data in obstacles_config:
            rel_x, rel_y, obstacle_type = obstacle_data
            abs_x = int(rel_x * map_rect.width)
            abs_y = int(rel_y * map_rect.height)
            x, y = map_coords_to_game_coords(abs_x, abs_y, map_rect)
            self.obstacles.add(Obstacle.create_obstacle(obstacle_type, self.game, x, y))

    def _add_monsters(self, monsters_config: list):
        """根据怪物配置添加怪物到场景中。"""
        map_rect = self.level_map.rect
        for monster_data in monsters_config:
            rel_x, rel_y, monster_type = monster_data
            abs_x = int(rel_x * map_rect.width)
            abs_y = int(rel_y * map_rect.height)
            x, y = map_coords_to_game_coords(abs_x, abs_y, map_rect)
            monster = Monster(self.game, monster_type, x, y)
            monster.set_target(self.game.player)
            self.monsters.add(monster)

    def _initialize_ui(self):
        """初始化关卡UI元素（分数和时间显示）"""
        self.score_board = SimpleText(
            self.game,
            self.game.settings.SCREEN_WIDTH,
            0,
            Anchor.TOPRIGHT,
            f"{self.score}分",
            text_color=(255, 255, 0),
            font_size=50
        )
        self.time_board = SimpleText(
            self.game,
            0,
            0,
            Anchor.TOPLEFT,
            f"剩余 {self.time_allowed} 秒",
            text_color=(0, 255, 0),
            font_size=50
        )
        self.hp_bar = HpBar(
            self.game,
            0,
            50,
            Anchor.TOPLEFT,
            self.game.player.max_hp,
            bar_width=150,
            bar_height=20,
            bg_color=(50, 50, 50),
            border_color=(255, 255, 255),
            border_width=2,
            show_text=True,
            font_size=12,
            text_color=(255, 255, 255)
        )
        self.monster_board = SimpleText(
            self.game, self.game.settings.SCREEN_WIDTH, 58,
            Anchor.TOPRIGHT, f"通关目标：{self.min_score}分",
            text_color=(255, 230, 80), font_size=26
        )
        self.boost_board = SimpleText(
            self.game, 0, 82, Anchor.TOPLEFT, "",
            text_color=(255, 190, 40), font_size=24
        )

    def draw(self):
        """
        绘制关卡场景
        按照以下顺序绘制：
        1. 关卡地图
        2. 道具（调用父类方法）
        3. 特效
        4. 分数和时间显示
        5. 玩家
        重写父类的draw方法
        """
        self.game.screen.blit(self.level_map.image, self.level_map.rect)
        for obstacle in self.obstacles:
            obstacle.draw(self.game.screen)
        super().draw()
        for monster in self.monsters:
            monster.draw(self.game.screen)
        self.effects.draw(self.game.screen)
        self.game.screen.blit(self.score_board.image, self.score_board.rect)
        self.game.screen.blit(self.time_board.image, self.time_board.rect)
        self.game.screen.blit(self.hp_bar.image, self.hp_bar.rect)
        self.game.screen.blit(self.monster_board.image, self.monster_board.rect)
        if self.game.player.get_attack_boost_remaining() > 0:
            self.game.screen.blit(self.boost_board.image, self.boost_board.rect)
        self.game.player.draw(self.game.screen)

    def update(self):
        """
        更新关卡场景
        更新地图、道具、特效和玩家状态，处理碰撞检测和游戏结束逻辑
        重写父类的update方法
        """
        self.level_map.update()
        super().update()
        delta_time = 1.0 / self.game.settings.FPS
        for monster in self.monsters:
            monster.update(delta_time)
            if self.game.cur_scene is not self:
                return
        for obstacle in self.obstacles:
            obstacle.update()
        self.effects.update()
        self._cleanup_expired_effects()
        self.game.player.update()
        self.game.player.update_invincible()
        self._update_attack_targets()

        self._handle_collisions()
        self._update_score()
        if self.game.cur_scene is not self:
            return
        self._update_time()
        if self.game.cur_scene is not self:
            return
        self._update_boost_board()
        self.hp_bar.set_hp(self.game.player.hp)

    def _update_attack_targets(self):
        """用黄色边框标出当前处于玩家攻击范围内的目标。"""
        attack_range = self.game.settings.PLAYER_ATTACK_RANGE
        player_x, player_y = self.game.player.x, self.game.player.y

        for target in (*self.monsters, *self.obstacles):
            distance = math.hypot(target.x - player_x, target.y - player_y)
            target.is_targeted = distance <= attack_range

    def _cleanup_expired_effects(self):
        """清理超过显示时间的临时特效。"""
        current_time = pygame.time.get_ticks()
        for effect in self.effects:
            if (hasattr(effect, 'lifetime') and
                    hasattr(effect, 'create_time') and
                    current_time - effect.create_time >= effect.lifetime):
                effect.kill()

    def _handle_collisions(self):
        """处理玩家与道具的碰撞"""
        collide_list = pygame.sprite.spritecollide(self.game.player, self.visual_units, True)
        for prop_item in collide_list:
            effect = DynamicImage(
                self.game, "explosion.png", 4, 8,
                self.effects, prop_item.x, prop_item.y,
                anchor=Anchor.CENTER, alpha=True,
                repeat=False, auto_delete=True
            )
            self.effects.add(effect)
            if getattr(prop_item, 'prop_type', None) == PropType.ATTACK_BOOST:
                self.game.player.activate_attack_boost()
                self.game.audio.play('boost')
            else:
                self.score += prop_item.points

    def register_monster_defeat(self, monster):
        """为首次击败的怪物计分并播放死亡音效。"""
        if monster.score_claimed:
            return
        monster.score_claimed = True
        self.score += monster.score_value
        self.game.audio.play('monster_down')

    def _update_boost_board(self):
        remaining = self.game.player.get_attack_boost_remaining()
        if remaining <= 0:
            self.boost_board.set_text("")
            return
        seconds = (remaining + 999) // 1000
        self.boost_board.text_color = (
            (255, 80, 60) if seconds <= 2 else (255, 190, 40)
        )
        self.boost_board.set_text(f"攻击强化：剩余 {seconds} 秒")

    def _update_score(self):
        """更新分数显示并检查是否通关"""
        self.score_board.set_text(f"{self.score}分")
        self.monster_board.set_text(
            f"目标进度：{min(self.score, self.min_score)}/{self.min_score}"
        )
        if self.score >= self.min_score:
            if self.index + 1 <= self.game.settings.TOTAL_LEVELS:
                self.game.cur_scene = LevelScene(self.game, self.index + 1)
            else:
                self.game.cur_scene = GameSuccessScene(self.game)
                self.game.game_state = GameState.GAME_ENDING
                self.game.audio.play('success')

    def _update_time(self):
        """更新时间显示并检查是否超时"""
        cur_time = pygame.time.get_ticks()
        passed_time = cur_time - self.start_time
        remaining_time = self.time_allowed - passed_time // 1000
        self.time_board.set_text(f"剩余 {remaining_time} 秒")
        if remaining_time <= 0:
            self.game.cur_scene = GameFailScene(self.game)
            self.game.game_state = GameState.GAME_ENDING
            self.game.audio.play('fail')

    def game_over(self):
        """游戏结束（玩家死亡）。"""
        self.game.cur_scene = GameFailScene(self.game)
        self.game.game_state = GameState.GAME_ENDING
        self.game.audio.play('fail')

    def check_mouse_event(self, event: pygame.event.Event):
        """
        响应鼠标事件
        关卡场景不处理鼠标事件，由游戏主类处理玩家控制
        重写父类的check_mouse_event方法
        """
        pass

    def update_map(self, delta_x: float, delta_y: float):
        """
        更新地图位置，实现视差滚动效果
        当玩家移动时，地图和道具会反向移动，保持玩家在屏幕中心

        参数:
            delta_x: 玩家在x方向的移动距离
            delta_y: 玩家在y方向的移动距离
        """
        rect = self.level_map.rect.copy()
        map_delta_x = -int(delta_x)
        map_delta_y = -int(delta_y)

        rect.x += map_delta_x
        if rect.x > 0:
            rect.x = 0
        elif rect.right < self.game.settings.SCREEN_WIDTH:
            rect.right = self.game.settings.SCREEN_WIDTH

        rect.y += map_delta_y
        if rect.y > 0:
            rect.y = 0
        elif rect.bottom < self.game.settings.SCREEN_HEIGHT:
            rect.bottom = self.game.settings.SCREEN_HEIGHT

        actual_delta_x = rect.x - self.level_map.rect.x
        actual_delta_y = rect.y - self.level_map.rect.y
        self.level_map.rect = rect

        # 同步移动所有道具
        for prop_item in self.visual_units:
            prop_item.x += actual_delta_x
            prop_item.y += actual_delta_y
            prop_item.rect = Anchor.set_rect(prop_item.rect, prop_item.x, prop_item.y, prop_item.anchor)

        for obstacle in self.obstacles:
            obstacle.x += actual_delta_x
            obstacle.y += actual_delta_y
            obstacle.rect = Anchor.set_rect(obstacle.rect, obstacle.x, obstacle.y, obstacle.anchor)

        for monster in self.monsters:
            monster.x += actual_delta_x
            monster.y += actual_delta_y
            monster.spawn_x += actual_delta_x
            monster.spawn_y += actual_delta_y
            monster.rect.center = (monster.x, monster.y)

        # 同步移动所有特效
        for effect in self.effects:
            effect.x += actual_delta_x
            effect.y += actual_delta_y
            if getattr(effect, 'anchor', None) is not None:
                effect.rect = Anchor.set_rect(effect.rect, effect.x, effect.y, effect.anchor)
            else:
                effect.rect.center = (effect.x, effect.y)

        # 同步移动玩家与目标点
        self.game.player.x += actual_delta_x
        self.game.player.y += actual_delta_y
        if hasattr(self.game.player, "destination"):
            self.game.player.destination = (
                self.game.player.destination[0] + actual_delta_x,
                self.game.player.destination[1] + actual_delta_y
            )


class GameSuccessScene(Scene):
    """
    游戏成功场景类
    显示游戏成功界面，包含成功背景图片和重新开始按钮
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化游戏成功场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        """初始化场景中的视觉元素"""
        self.visual_units.add(
            StaticImage(self.game, "success.jpg", 0, 0, Anchor.TOPLEFT),
            Button(self.game, 400, 500, Anchor.CENTER, "重新开始",
                   size="text", button_clicked=self._restart)
        )

    def _restart(self, game):
        """
        处理重新开始按钮点击事件
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = WelcomeScene(game)
        game.game_state = GameState.WELCOME


class GameFailScene(Scene):
    """
    游戏失败场景类
    显示游戏失败界面，包含失败背景图片和重新开始按钮
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化游戏失败场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        """初始化场景中的视觉元素"""
        self.visual_units.add(
            StaticImage(self.game, "fail.jpg", 0, 0, Anchor.TOPLEFT),
            Button(self.game, 400, 500, Anchor.CENTER, "重新开始",
                   size="text", button_clicked=self._restart)
        )

    def _restart(self, game):
        """
        处理重新开始按钮点击事件
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = WelcomeScene(game)
        game.game_state = GameState.WELCOME


class GameSettingScene(Scene):
    """
    游戏设置场景类
    显示游戏设置界面，当前尚未实现具体功能
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化游戏设置场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        self.volume_text = SimpleText(
            self.game, 400, 390, Anchor.CENTER,
            f"音量：{self.game.audio.volume}%",
            text_color=(255, 255, 255), font_size=28
        )
        self.music_checkbox = Checkbox(
            self.game, 250, 205, "背景音乐",
            self.game.audio.music_on, self.game.audio.set_music_on
        )
        self.sound_checkbox = Checkbox(
            self.game, 250, 270, "游戏音效",
            self.game.audio.sound_on, self.game.audio.set_sound_on
        )
        self.volume_slider = Slider(
            self.game, 240, 330, self.game.audio.volume,
            self._change_volume
        )
        self.visual_units.add(
            SettingBackground(self.game),
            SimpleText(self.game, 400, 105, Anchor.CENTER, "声音设置",
                       text_color=(255, 230, 80), font_size=52),
            self.music_checkbox,
            self.sound_checkbox,
            self.volume_slider,
            self.volume_text,
            Button(self.game, 400, 500, Anchor.CENTER, "返回主菜单",
                   size="text", button_clicked=self._back,
                   text_color=(255, 255, 255), font_size=30)
        )

    def _change_volume(self, value):
        self.game.audio.set_volume(value)
        self.volume_text.set_text(f"音量：{value}%")

    def _back(self, game):
        game.cur_scene = WelcomeScene(game)
        game.game_state = GameState.WELCOME


class XiuLuoScene(Scene):
    """
    地狱修罗场景类，彩蛋场景
    显示地狱修罗背景和标题，点击后跳转到游戏设置场景
    继承自Scene基类
    """
    def __init__(self, game):
        """
        初始化地狱修罗场景
        参数:
            game: 当前游戏实例
        """
        super().__init__(game)
        self._initialize_visual_elements()

    def _initialize_visual_elements(self):
        """初始化场景中的视觉元素"""
        self.visual_units.add(
            StaticImage(self.game, "1.jpg", 0, 0, Anchor.TOPLEFT),
            Button(self.game, 400, 100, Anchor.CENTER, "地狱修罗",
                   size="text", button_clicked=self._go_to_setting,
                   text_color=(255, 0, 0), font_size=100)
        )

    def _go_to_setting(self, game):
        """
        处理按钮点击事件
        参数:
            game: 当前游戏实例
        """
        game.cur_scene = GameSettingScene(game)
        game.game_state = GameState.GAME_SETTING
