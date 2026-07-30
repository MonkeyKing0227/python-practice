import pygame
import pygame.freetype
import sys
import os
from setting import GameSettings
from audio import AudioManager
from visual import PlayerAttackEffect
from utils import GameState
import scene


class WildWorld:
    """
    游戏主类，负责游戏的初始化、运行和状态管理
    作为整个游戏的核心控制器，本类管理游戏循环、事件处理、
    场景切换和玩家控制。

    属性:
        settings: 游戏配置对象
        screen: pygame显示窗口
        game_state: 当前游戏状态
        player: 当前玩家角色
        cur_scene: 当前活动场景
        working_dir: 游戏工作目录
        mouse_down_position: 鼠标按下位置
        mouse_up_position: 鼠标弹起位置
    """

    def __init__(self):
        """
        初始化游戏
        执行以下步骤：
        1. 初始化pygame和pygame.freetype
        2. 设置工作目录
        3. 加载游戏配置
        4. 创建游戏窗口
        5. 设置窗口标题
        6. 初始化游戏状态
        7. 创建初始场景（欢迎场景）
        """
        pygame.init()
        pygame.freetype.init()

        self._set_working_directory()

        self.settings = GameSettings()
        self.screen = pygame.display.set_mode(
            (self.settings.SCREEN_WIDTH, self.settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption("荒野寻宝")

        self.audio = AudioManager(self)
        self.game_state = GameState.WELCOME
        self.player = None
        self.cur_scene = scene.WelcomeScene(self)

        self.mouse_down_position = (0, 0)
        self.mouse_up_position = (0, 0)

    def _set_working_directory(self):
        """设置游戏工作目录"""
        self.working_dir = os.path.dirname(__file__) + os.sep
        print(f"游戏工作目录: {self.working_dir}")

    def run(self):
        """
        游戏主循环
        持续执行以下步骤直到游戏退出：
        1. 处理事件（键盘、鼠标）
        2. 更新游戏状态
        3. 绘制游戏画面
        4. 控制帧率

        使用pygame.time.Clock控制帧率，确保游戏运行流畅
        """
        clock = pygame.time.Clock()
        while True:
            self._check_events()
            self._update_state()
            self._update_screen()
            clock.tick(self.settings.FPS)

    def _check_events(self):
        """
        处理游戏事件
        遍历pygame事件队列，处理以下事件类型：
        - QUIT: 退出游戏
        - KEYDOWN: 键盘按下事件
        - KEYUP: 键盘释放事件
        - MOUSEMOTION/MOUSEBUTTONDOWN/MOUSEBUTTONUP: 鼠标事件

        鼠标事件会分发给当前场景处理，如果处于关卡进行状态，
        还会额外处理玩家移动控制。
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._handle_key_down(event)
            elif event.type == pygame.KEYUP:
                self._handle_key_up(event)
            elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                self.cur_scene.check_mouse_event(event)
                if self.game_state == GameState.LEVEL_PLAYING:
                    self._handle_mouse_event(event)

    def _handle_key_down(self, event: pygame.event.Event):
        """
        处理键盘按下事件
        参数:
            event: pygame键盘事件对象
        当前只处理Q键退出游戏
        """
        if event.key == pygame.K_q:
            sys.exit()

    def _handle_key_up(self, event: pygame.event.Event):
        """
        处理键盘释放事件
        参数:
            event: pygame键盘事件对象
        当前未实现具体功能
        """
        pass

    def _handle_mouse_event(self, event: pygame.event.Event):
        """
        处理鼠标事件
        记录鼠标按下和弹起的位置，当鼠标点击（按下和弹起位置接近）时，
        调用移动玩家方法。

        参数:
            event: pygame鼠标事件对象
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.mouse_down_position = (event.pos[0], event.pos[1])
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.mouse_up_position = (event.pos[0], event.pos[1])
                distance = (abs(self.mouse_down_position[0] - self.mouse_up_position[0]) ** 2 +
                            abs(self.mouse_down_position[1] - self.mouse_up_position[1]) ** 2) ** 0.5
                if distance <= 5:
                    if not self._try_attack():
                        self._move_player()

    def _move_player(self):
        """
        移动玩家到鼠标点击位置
        调用玩家角色的move_to方法，将玩家移动到鼠标弹起的位置。
        注意：只有当玩家对象存在时才能移动。
        """
        if self.player is not None:
            self.player.move_to(self.mouse_up_position[0], self.mouse_up_position[1])

    def _try_attack(self) -> bool:
        """
        尝试攻击鼠标点击位置附近的怪物或障碍物。

        返回：
            如果成功攻击返回True，否则返回False。
        """
        if self.player is None:
            return False

        click_x, click_y = self.mouse_up_position
        multiplier = self.player.get_attack_multiplier()

        for monster in self.cur_scene.monsters:
            if (monster.is_targeted and
                    monster.rect.collidepoint(click_x, click_y)):
                self._show_player_attack(monster.rect.center)
                self.audio.play('attack')
                monster.take_damage(
                    self.settings.PLAYER_MONSTER_DAMAGE * multiplier
                )
                self.audio.play('hit')
                if monster.defeated:
                    self.cur_scene.register_monster_defeat(monster)
                return True

        for obstacle in self.cur_scene.obstacles:
            if (obstacle.is_targeted and
                    obstacle.rect.collidepoint(click_x, click_y)):
                self._show_player_attack(obstacle.rect.center)
                self.audio.play('attack')
                obstacle.take_damage(
                    self.settings.PLAYER_OBSTACLE_DAMAGE * multiplier
                )
                self.audio.play('hit')
                return True

        return False

    def _show_player_attack(self, target_pos):
        """把玩家攻击特效加入当前关卡的临时特效组。"""
        if hasattr(self.cur_scene, 'effects'):
            self.cur_scene.effects.add(
                PlayerAttackEffect((self.player.x, self.player.y), target_pos)
            )

    def _update_state(self):
        """
        更新游戏状态
        调用当前场景的update方法，更新场景中所有元素的状态。
        """
        self.cur_scene.update()

    def _update_screen(self):
        """
        更新游戏画面
        执行以下步骤：
        1. 使用背景色填充屏幕
        2. 调用当前场景的draw方法绘制场景
        3. 刷新显示，让最近绘制的画面可见
        """
        self.screen.fill(self.settings.BACKGROUND_COLOR)
        self.cur_scene.draw()
        pygame.display.flip()
