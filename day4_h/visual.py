import pygame
import pygame.freetype
import os
import math
import random
from utils import Anchor, load_image
from setting import GameSettings


class VisualUnit(pygame.sprite.Sprite):
    """
    视觉单元基类，所有游戏界面元素的父类
    提供统一的位置管理、锚点定位和事件响应接口
    继承自pygame.sprite.Sprite，支持精灵组管理和碰撞检测

    属性:
        game: 当前游戏实例
        x, y: 元素在屏幕上的位置坐标
        anchor: 锚点类型，决定元素的定位方式
        image: 显示的图像表面
        rect: 元素的外框矩形，用于碰撞检测和位置管理
    """
    def __init__(self, game, x: float = 0, y: float = 0, anchor: Anchor = Anchor.TOPLEFT):
        """
        初始化视觉单元
        参数:
            game: 当前游戏实例
            x, y: 元素在屏幕上的位置坐标
            anchor: 锚点类型，决定元素的定位方式
        """
        super().__init__()
        self.game = game
        self.x = x
        self.y = y
        self.anchor = anchor
        self.image = None
        self.rect = None

    def check_mouse_event(self, event: pygame.event.Event):
        """
        响应鼠标事件
        子类可以重写此方法以实现自定义的鼠标交互逻辑
        参数:
            event: pygame事件对象
        """
        pass

    def update(self):
        """
        更新视觉单元
        子类可以重写此方法以实现动画效果或状态更新
        """
        pass


class StaticImage(VisualUnit):
    """
    静态图片类，用于显示不变化的图像
    支持图片缩放、透明度设置和透明颜色键

    属性:
        image_name: 图片文件名
        show_size: 显示尺寸（可选，不设置则使用原始尺寸）
        alpha: 是否启用透明通道
        colorkey: 透明颜色键（可选）
    """
    def __init__(self, game, image_name: str,
                 x: float = 0, y: float = 0,
                 anchor: Anchor = Anchor.TOPLEFT,
                 show_size: tuple = None, alpha: bool = False,
                 colorkey: tuple = None):
        """
        初始化静态图片
        参数:
            game: 当前游戏实例
            image_name: 图片文件名（含后缀名）
            x, y: 元素在屏幕上的位置坐标
            anchor: 锚点类型
            show_size: 显示尺寸（宽, 高），为None时使用原始尺寸
            alpha: 是否启用透明通道
            colorkey: 透明颜色键，指定哪种颜色设为透明
        """
        super().__init__(game, x, y, anchor)
        self.image = self._load_and_process_image(image_name, show_size, alpha, colorkey)
        self.rect = self.image.get_rect()
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)

    def _load_and_process_image(self, image_name: str, show_size: tuple, alpha: bool, colorkey: tuple) -> pygame.Surface:
        """
        加载并处理图片
        参数:
            image_name: 图片文件名
            show_size: 显示尺寸
            alpha: 是否启用透明通道
            colorkey: 透明颜色键
        返回:
            处理后的pygame.Surface对象
        """
        image = load_image(self.game, image_name)
        if image is None:
            return pygame.Surface((100, 100))

        if show_size and show_size != image.get_rect().size:
            image = pygame.transform.scale(image, show_size)

        if alpha:
            image = image.convert_alpha()
        else:
            image = image.convert()

        if colorkey:
            image.set_colorkey(colorkey)

        return image


class DynamicImage(VisualUnit):
    """
    动态图片类，用于播放由多帧组成的动画
    支持循环播放、单次播放和自动删除功能
    通过将一张包含多帧的图片分割成子图片来实现动画效果

    属性:
        image_name: 图片文件名
        rows: 子图片行数
        columns: 子图片列数
        parent: 父精灵组（用于自动删除）
        show_size: 显示尺寸
        alpha: 是否启用透明通道
        colorkey: 透明颜色键
        repeat: 是否循环播放
        auto_delete: 播放结束后是否自动删除
        frame: 当前帧索引
        last_frame: 最后一帧索引
        frame_width: 单帧宽度
        frame_height: 单帧高度
    """
    def __init__(self, game, image_name: str, rows: int, columns: int,
                 parent: pygame.sprite.Group = None,
                 x: float = 0, y: float = 0,
                 anchor: Anchor = Anchor.TOPLEFT,
                 show_size: tuple = None, alpha: bool = False,
                 colorkey: tuple = None, repeat: bool = False,
                 auto_delete: bool = True):
        """
        初始化动态图片
        参数:
            game: 当前游戏实例
            image_name: 图片文件名（含后缀名）
            rows: 子图片行数
            columns: 子图片列数
            parent: 父精灵组，用于播放结束后自动删除
            x, y: 元素在屏幕上的位置坐标
            anchor: 锚点类型
            show_size: 显示尺寸（宽, 高），为None时使用原始尺寸
            alpha: 是否启用透明通道
            colorkey: 透明颜色键
            repeat: 是否循环播放
            auto_delete: 播放结束后是否自动从父组中删除
        """
        super().__init__(game, x, y, anchor)
        self.whole_image = self._load_and_process_image(image_name, rows, columns, show_size, alpha, colorkey)
        self.rows = rows
        self.columns = columns
        self.frame_width = self.whole_image.get_width() // columns
        self.frame_height = self.whole_image.get_height() // rows
        self.last_frame = rows * columns - 1
        self.frame = 0
        self.repeat = repeat
        self.parent = parent
        self.auto_delete = auto_delete
        self._set_current_frame()

    def _load_and_process_image(self, image_name: str, rows: int, columns: int,
                                show_size: tuple, alpha: bool, colorkey: tuple) -> pygame.Surface:
        """
        加载并处理动态图片
        参数:
            image_name: 图片文件名
            rows: 行数
            columns: 列数
            show_size: 显示尺寸
            alpha: 是否启用透明通道
            colorkey: 透明颜色键
        返回:
            处理后的pygame.Surface对象
        """
        image = load_image(self.game, image_name)
        if image is None:
            return pygame.Surface((columns * 100, rows * 100))

        original_frame_width = image.get_width() // columns
        original_frame_height = image.get_height() // rows

        if show_size and show_size != (original_frame_width, original_frame_height):
            image = pygame.transform.scale(image, (show_size[0] * columns, show_size[1] * rows))

        if alpha:
            image = image.convert_alpha()
        else:
            image = image.convert()

        if colorkey:
            image.set_colorkey(colorkey)

        return image

    def _set_current_frame(self):
        """
        设置当前帧的图像和位置
        根据frame索引从整幅图片中截取对应的子图片，并设置其显示位置
        """
        frame_x = self.frame % self.columns * self.frame_width
        frame_y = self.frame // self.columns * self.frame_height
        rect = pygame.Rect(frame_x, frame_y, self.frame_width, self.frame_height)
        self.image = self.whole_image.subsurface(rect)
        self.rect = pygame.Rect(0, 0, self.frame_width, self.frame_height)
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)

    def update(self):
        """
        更新动画帧
        每帧调用一次，推进动画到下一帧
        如果动画播放完毕且不循环，则停止播放并根据设置决定是否自动删除
        """
        if self.frame < 0:
            return
        self._set_current_frame()
        self.frame += 1
        if self.frame > self.last_frame:
            if self.repeat:
                self.frame = 0
            else:
                self.frame = -1
                if self.auto_delete and self.parent:
                    self.parent.remove(self)


class SimpleText(VisualUnit):
    """
    简单文本类，用于在界面上显示文本信息
    支持字体、字号、颜色等设置，并提供文本更新功能

    属性:
        text: 显示的文本内容
        font: pygame.freetype.Font对象
        text_color: 文本颜色
    """
    def __init__(self, game, x: float, y: float, anchor: Anchor, text: str, **kwargs):
        """
        初始化简单文本
        参数:
            game: 当前游戏实例
            x, y: 文本在屏幕上的位置坐标
            anchor: 锚点类型
            text: 显示的文本内容
            **kwargs: 可选参数
                font_name: 字体名称，默认为"方正粗黑宋简体"
                font_size: 字体大小，默认为20
                text_color: 文本颜色，默认为蓝色(0, 0, 255)
        """
        super().__init__(game, x, y, anchor)
        font_name = kwargs.get("font_name", GameSettings.DEFAULT_FONT_NAME)
        font_size = kwargs.get("font_size", GameSettings.DEFAULT_FONT_SIZE)
        self.text_color = kwargs.get("text_color", GameSettings.DEFAULT_TEXT_COLOR)
        font_path = os.path.join(game.working_dir, "data", f"{font_name}.ttf")
        self.font = pygame.freetype.Font(font_path, font_size)
        self.set_text(text)

    def set_text(self, text: str):
        """
        更新显示的文本内容
        参数:
            text: 新的文本内容
        """
        self.image, _ = self.font.render(text, fgcolor=self.text_color)
        self.image = self.image.convert_alpha()
        self.rect = self.image.get_rect()
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)


class Button(VisualUnit):
    """
    按钮类，用于创建可交互的按钮控件
    支持多种样式设置，包括背景图片、边框、文本颜色等
    提供正常状态和悬停状态的视觉反馈，以及点击事件处理

    属性:
        text: 按钮上的文本
        button_clicked: 点击事件回调函数
        bg_color: 背景颜色
        bg_img: 正常状态背景图片
        bg_img_hover: 悬停状态背景图片
        text_surface: 正常状态文本表面
        text_hover_surface: 悬停状态文本表面
        border_color: 正常状态边框颜色
        border_color_hover: 悬停状态边框颜色
        border_width: 正常状态边框宽度
        border_width_hover: 悬停状态边框宽度
        click_offset: 点击时的偏移量
        state: 当前状态("normal"或"hover")
        click_down: 是否处于按下状态
    """
    def __init__(self, game, x: float, y: float, anchor: Anchor,
                 text: str, button_clicked=None, **kwargs):
        """
        初始化按钮
        参数:
            game: 当前游戏实例
            x, y: 按钮在屏幕上的位置坐标
            anchor: 锚点类型
            text: 按钮上显示的文本内容
            button_clicked: 点击事件回调函数，接收游戏实例作为参数
            **kwargs: 可选参数
                bg_color: 背景颜色
                colorkey: 透明颜色键
                bg_img: 正常状态背景图片名称
                bg_img_hover: 悬停状态背景图片名称
                alpha: 背景图片是否启用透明通道
                border_color: 正常状态边框颜色，默认为灰色(192, 192, 192)
                border_width: 正常状态边框宽度，默认为2
                border_color_hover: 悬停状态边框颜色，默认为黄色(255, 255, 0)
                border_width_hover: 悬停状态边框宽度，默认为2
                font_name: 字体名称，默认为"方正粗黑宋简体"
                font_size: 字体大小，默认为20
                text_color: 正常状态文本颜色，默认为蓝色(0, 0, 255)
                text_color_hover: 悬停状态文本颜色，默认为绿色(0, 255, 0)
                pad: 文本与按钮边界的间距，默认为(10, 5)
                size: 按钮尺寸，可选"img"、"text"或(宽,高)元组
                click_offset: 点击时的偏移量，默认为(2, 2)
        """
        super().__init__(game, x, y, anchor)
        self.button_clicked = button_clicked
        self._parse_kwargs(kwargs)
        self._initialize_images(text)
        self._initialize_button_state()

    def _parse_kwargs(self, kwargs):
        """解析可选参数"""
        self.bg_color = kwargs.get("bg_color", None)
        self.colorkey = kwargs.get("colorkey", None)
        self.alpha = kwargs.get("alpha", False)

        self.bg_img = None
        self.bg_img_hover = None
        if "bg_img" in kwargs:
            self.bg_img = load_image(self.game, kwargs["bg_img"])
        if "bg_img_hover" in kwargs:
            self.bg_img_hover = load_image(self.game, kwargs["bg_img_hover"])
            assert self.bg_img, "提供bg_img_hover时必须同时提供bg_img"
        if self.bg_img and self.bg_img_hover:
            assert self.bg_img.get_rect().size == self.bg_img_hover.get_rect().size, \
                "bg_img和bg_img_hover尺寸必须一致"

        self.font_name = kwargs.get("font_name", GameSettings.DEFAULT_FONT_NAME)
        self.font_size = kwargs.get("font_size", GameSettings.DEFAULT_FONT_SIZE)
        self.text_color = kwargs.get("text_color", GameSettings.DEFAULT_TEXT_COLOR)
        self.text_color_hover = kwargs.get("text_color_hover", (0, 255, 0))

        self.border_color = kwargs.get("border_color", (192, 192, 192))
        self.border_width = kwargs.get("border_width", 2)
        self.border_color_hover = kwargs.get("border_color_hover", (255, 255, 0))
        self.border_width_hover = kwargs.get("border_width_hover", 2)

        self.click_offset = kwargs.get("click_offset", (2, 2))
        self.pad = kwargs.get("pad", (10, 5))
        self.size = kwargs.get("size", "img")

    def _initialize_images(self, text):
        """初始化按钮图片和文本"""
        self.text_content = text
        font_path = os.path.join(self.game.working_dir, "data", f"{self.font_name}.ttf")
        font = pygame.freetype.Font(font_path, self.font_size)

        self.text_surface, _ = font.render(text, fgcolor=self.text_color)
        self.text_surface = self.text_surface.convert_alpha()

        self.text_hover_surface, _ = font.render(text, fgcolor=self.text_color_hover)
        self.text_hover_surface = self.text_hover_surface.convert_alpha()

        self._calculate_size()
        self._prepare_background_images()

    def _calculate_size(self):
        """计算按钮尺寸"""
        if isinstance(self.size, str):
            assert self.size in ("img", "text"), "size参数只能是'img'或'text'"
            if self.size == "img":
                assert self.bg_img, "size='img'时必须提供bg_img"
                self.size = self.bg_img.get_rect().size
            else:
                assert self.text_content, "size='text'时text不能为空"
                rect = self.text_surface.get_rect()
                self.size = (rect.width + 2 * self.pad[0], rect.height + 2 * self.pad[1])
        else:
            self.size = self.size

    def _prepare_background_images(self):
        """准备背景图片"""
        if self.bg_img:
            self.bg_img = pygame.transform.scale(self.bg_img, self.size)
        if self.bg_img_hover:
            self.bg_img_hover = pygame.transform.scale(self.bg_img_hover, self.size)

        if self.bg_img:
            if self.alpha:
                self.bg_img = self.bg_img.convert_alpha()
            else:
                self.bg_img = self.bg_img.convert()
        if self.bg_img_hover:
            if self.alpha:
                self.bg_img_hover = self.bg_img_hover.convert_alpha()
            else:
                self.bg_img_hover = self.bg_img_hover.convert()

    def _initialize_button_state(self):
        """初始化按钮状态"""
        self.state = "normal"
        self.click_down = False
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self._rect = self.image.get_rect()
        self._rect = Anchor.set_rect(self._rect, self.x, self.y, self.anchor)
        self.rect = self._rect.copy()

        if self.colorkey:
            self.image.set_colorkey(self.colorkey)

    def update(self):
        """
        更新按钮外观
        根据当前状态（正常/悬停/按下）重新绘制按钮
        """
        if self.bg_color:
            self.image.fill(self.bg_color)
        rect = self.image.get_rect()
        if self.state == "normal":
            self._draw_normal_state(rect)
        else:
            self._draw_hover_state(rect)

        if self.click_down:
            self.rect.top = self._rect.top + self.click_offset[0]
            self.rect.left = self._rect.left + self.click_offset[1]
        else:
            self.rect.topleft = self._rect.topleft

    def _draw_normal_state(self, rect: pygame.Rect):
        """绘制正常状态的按钮"""
        if self.bg_img:
            img_rect = self.bg_img.get_rect()
            img_rect.center = rect.center
            self.image.blit(self.bg_img, img_rect)

        text_rect = self.text_surface.get_rect()
        text_rect.center = rect.center
        self.image.blit(self.text_surface, text_rect)

        pygame.draw.rect(self.image, self.border_color, rect, self.border_width)

    def _draw_hover_state(self, rect: pygame.Rect):
        """绘制悬停状态的按钮"""
        if self.bg_img_hover:
            img_rect = self.bg_img_hover.get_rect()
            img_rect.center = rect.center
            self.image.blit(self.bg_img_hover, img_rect)
        elif self.bg_img:
            img_rect = self.bg_img.get_rect()
            img_rect.center = rect.center
            self.image.blit(self.bg_img, img_rect)

        text_rect = self.text_hover_surface.get_rect()
        text_rect.center = rect.center
        self.image.blit(self.text_hover_surface, text_rect)

        pygame.draw.rect(self.image, self.border_color_hover, rect, self.border_width_hover)

    def check_mouse_event(self, event: pygame.event.Event):
        """
        响应鼠标事件
        处理鼠标移动、按下和弹起事件，更新按钮状态并触发点击回调
        参数:
            event: pygame事件对象
        """
        if event.type == pygame.MOUSEMOTION:
            if self._rect.collidepoint(event.pos):
                self.state = "hover"
            else:
                self.state = "normal"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self._rect.collidepoint(event.pos):
                self.click_down = True
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                if self._rect.collidepoint(event.pos) and self.click_down:
                    if self.button_clicked:
                        self.button_clicked(self.game)
                self.click_down = False


class PlayerAttackEffect(pygame.sprite.Sprite):
    """朝目标方向展开的短时金色挥砍与粒子效果。"""

    def __init__(self, start_pos, target_pos):
        super().__init__()
        self.x, self.y = start_pos
        self.target_pos = target_pos
        self.create_time = pygame.time.get_ticks()
        self.lifetime = 320
        self.angle = math.atan2(target_pos[1] - self.y,
                                target_pos[0] - self.x)
        rng = random.Random(self.create_time)
        self.particles = [
            (rng.uniform(-0.45, 0.45), rng.uniform(0.55, 1.0))
            for _ in range(10)
        ]
        self.image = pygame.Surface((180, 180), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))
        self.update()

    def update(self):
        elapsed = pygame.time.get_ticks() - self.create_time
        progress = min(1.0, elapsed / self.lifetime)
        if progress >= 1.0:
            self.kill()
            return

        self.image.fill((0, 0, 0, 0))
        alpha = int(255 * (1.0 - progress))
        radius = int(35 + 42 * progress)
        center = (90, 90)
        start_angle = -self.angle - 0.72
        end_angle = -self.angle + 0.72
        arc_rect = pygame.Rect(center[0] - radius, center[1] - radius,
                               radius * 2, radius * 2)
        pygame.draw.arc(self.image, (255, 220, 70, alpha), arc_rect,
                        start_angle, end_angle, 7)
        pygame.draw.arc(self.image, (255, 255, 220, alpha), arc_rect,
                        start_angle + 0.08, end_angle - 0.08, 2)

        for offset, speed in self.particles:
            direction = self.angle + offset
            distance = (25 + 75 * progress) * speed
            px = center[0] + math.cos(direction) * distance
            py = center[1] + math.sin(direction) * distance
            size = max(1, int(4 * (1.0 - progress)))
            pygame.draw.circle(self.image, (255, 170, 30, alpha),
                               (round(px), round(py)), size)


class Checkbox(VisualUnit):
    """带文字标签的布尔开关。"""

    def __init__(self, game, x, y, text, checked=True, changed=None):
        super().__init__(game, x, y, Anchor.TOPLEFT)
        self.text = text
        self.checked = checked
        self.changed = changed
        self.font = pygame.freetype.Font(
            os.path.join(game.working_dir, 'data',
                         f'{GameSettings.DEFAULT_FONT_NAME}.ttf'), 28)
        self.image = pygame.Surface((300, 46), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.update()

    def update(self):
        self.image.fill((0, 0, 0, 0))
        box = pygame.Rect(4, 7, 30, 30)
        pygame.draw.rect(self.image, (245, 245, 245), box)
        pygame.draw.rect(self.image, (60, 60, 60), box, 3)
        if self.checked:
            pygame.draw.line(self.image, (30, 170, 70), (10, 22), (17, 29), 4)
            pygame.draw.line(self.image, (30, 170, 70), (17, 29), (29, 13), 4)
        label, _ = self.font.render(self.text, fgcolor=(255, 255, 255))
        self.image.blit(label, (46, 8))

    def check_mouse_event(self, event):
        if (event.type == pygame.MOUSEBUTTONUP and event.button == 1 and
                self.rect.collidepoint(event.pos)):
            self.checked = not self.checked
            if self.changed:
                self.changed(self.checked)
            self.update()


class SettingBackground(VisualUnit):
    """不依赖图片素材的设置页渐变背景和内容面板。"""

    def __init__(self, game):
        super().__init__(game, 0, 0, Anchor.TOPLEFT)
        width = game.settings.SCREEN_WIDTH
        height = game.settings.SCREEN_HEIGHT
        self.image = pygame.Surface((width, height)).convert()
        for y in range(height):
            ratio = y / max(1, height - 1)
            color = (int(12 + 16 * ratio), int(28 + 22 * ratio),
                     int(52 + 35 * ratio))
            pygame.draw.line(self.image, color, (0, y), (width, y))
        panel = pygame.Rect(145, 55, 510, 500)
        pygame.draw.rect(self.image, (20, 35, 58), panel, border_radius=20)
        pygame.draw.rect(self.image, (80, 145, 190), panel, 3,
                         border_radius=20)
        self.rect = self.image.get_rect()


class Slider(VisualUnit):
    """支持点击和拖动的 0 到 100 音量滑块。"""

    def __init__(self, game, x, y, value=60, changed=None):
        super().__init__(game, x, y, Anchor.TOPLEFT)
        self.value = max(0, min(100, int(value)))
        self.changed = changed
        self.dragging = False
        self.image = pygame.Surface((320, 42), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.update()

    def _set_from_mouse(self, mouse_x):
        self.value = max(0, min(100, round((mouse_x - self.rect.x - 10) / 3)))
        if self.changed:
            self.changed(self.value)
        self.update()

    def update(self):
        self.image.fill((0, 0, 0, 0))
        pygame.draw.rect(self.image, (80, 80, 80), (10, 18, 300, 6))
        pygame.draw.rect(self.image, (30, 160, 240),
                         (10, 18, self.value * 3, 6))
        pygame.draw.circle(self.image, (250, 250, 250),
                           (10 + self.value * 3, 21), 11)

    def check_mouse_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self._set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self._set_from_mouse(event.pos[0])
            self.dragging = False


class HpBar(VisualUnit):
    """
    血条组件

    用于显示角色的当前血量和最大血量，并根据血量比例改变颜色。
    """

    def __init__(self, game, x: float, y: float, anchor: Anchor,
                 max_hp: int, bar_width: int = 100, bar_height: int = 15,
                 **kwargs):
        """
        初始化血条

        可选参数：
            bg_color: 背景颜色，默认为深灰色
            border_color: 边框颜色，默认为白色
            border_width: 边框宽度，默认为2
            show_text: 是否显示血量文字，默认为True
            font_name: 字体名称，默认为项目默认字体
            font_size: 字体大小，默认为12
            text_color: 文字颜色，默认为白色
        """
        super().__init__(game, x, y, anchor)

        self.max_hp = max_hp
        self.current_hp = max_hp

        self.bar_width = bar_width
        self.bar_height = bar_height

        self.bg_color = kwargs.get('bg_color', (50, 50, 50))
        self.border_color = kwargs.get('border_color', (255, 255, 255))
        self.border_width = kwargs.get('border_width', 2)

        self.show_text = kwargs.get('show_text', True)
        font_name = kwargs.get('font_name', GameSettings.DEFAULT_FONT_NAME)
        font_size = kwargs.get('font_size', 12)
        self.text_color = kwargs.get('text_color', (255, 255, 255))

        font_path = os.path.join(game.working_dir, 'data', f'{font_name}.ttf')
        self.font = pygame.freetype.Font(font_path, font_size)

        self._update_image()

    def _update_image(self):
        """更新血条图像。"""
        self.image = pygame.Surface(
            (self.bar_width, self.bar_height), pygame.SRCALPHA
        )
        pygame.draw.rect(
            self.image, self.bg_color,
            (0, 0, self.bar_width, self.bar_height)
        )

        hp_ratio = self.current_hp / self.max_hp
        hp_color = self._get_hp_color(hp_ratio)
        hp_width = max(0, self.bar_width * hp_ratio)
        pygame.draw.rect(
            self.image, hp_color,
            (0, 0, hp_width, self.bar_height)
        )

        pygame.draw.rect(
            self.image, self.border_color,
            (0, 0, self.bar_width, self.bar_height),
            self.border_width
        )

        if self.show_text:
            text = f"{self.current_hp}/{self.max_hp}"
            text_surface, text_rect = self.font.render(text, self.text_color)
            text_surface = text_surface.convert_alpha()
            text_rect.center = (self.bar_width // 2, self.bar_height // 2)
            self.image.blit(text_surface, text_rect)

        self.rect = self.image.get_rect()
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)

    def _get_hp_color(self, hp_ratio: float) -> tuple:
        """根据血量比例获取血条颜色。"""
        if hp_ratio > 0.6:
            return (0, 255, 0)
        elif hp_ratio > 0.3:
            return (255, 255, 0)
        return (255, 0, 0)

    def set_hp(self, hp: int):
        """设置当前血量。"""
        self.current_hp = max(0, min(hp, self.max_hp))
        self._update_image()

    def update_hp(self, delta_hp: int):
        """按增减量更新血量。"""
        self.set_hp(self.current_hp + delta_hp)

    def is_dead(self) -> bool:
        """判断角色是否死亡。"""
        return self.current_hp <= 0


class DynamicMotionSet(VisualUnit):
    """
    动态动作集合类，用于管理角色等复杂对象的多种状态动画
    支持在不同状态下显示不同的动画效果，如站立、行走、攻击等
    每个状态可以是静态图片或动态图片，并支持自定义的状态切换回调

    属性:
        state_map: 状态映射字典，键为状态标识，值为状态配置
        state: 当前状态
        before_update: 更新前回调函数
        after_update: 更新后回调函数
        state_start: 状态开始时回调函数
        state_end: 状态结束时回调函数
        is_starting: 是否为状态开始
        start_time: 状态开始时间
    """
    def __init__(self, game, x: float, y: float, anchor: Anchor,
                 initial_state: tuple, params: list):
        """
        初始化动态动作集合
        参数:
            game: 当前游戏实例
            x, y: 元素在屏幕上的位置坐标
            anchor: 锚点类型
            initial_state: 初始状态，格式为(状态名称, 方向角度)
            params: 状态配置列表，每个元素是一个字典，包含：
                state: 状态标识
                img: 图片名称
                img_type: 图片类型('static'或'dynamic')
                rows/columns: 动态图片的行列数
                show_size: 显示尺寸
                frame_interval_time: 帧间隔时间（毫秒）
                repeat_count: 重复播放次数(0表示无限循环)
                alpha: 是否启用透明通道
                colorkey: 透明颜色键
        """
        super().__init__(game, x, y, anchor)
        self.state_map = self._build_state_map(params)
        self.state = initial_state
        assert self.state in self.state_map, "初始状态必须在状态配置中定义"

        self.before_update = None
        self.after_update = None
        self.state_start = None
        self.state_end = None
        self.is_starting = True
        self.start_time = None

    def _build_state_map(self, params: list) -> dict:
        """
        构建状态映射字典
        参数:
            params: 状态配置列表
        返回:
            状态映射字典
        """
        state_map = {}
        for param in params:
            assert isinstance(param, dict), "状态配置必须是字典"
            assert "state" in param, "状态配置必须包含state键"
            state = param["state"]
            state_map[state] = {}

            assert "img" in param, "状态配置必须包含img键"
            state_map[state]["img"] = load_image(self.game, param["img"])

            assert "img_type" in param, "状态配置必须包含img_type键"
            assert param["img_type"] in ("static", "dynamic"), \
                "img_type只能是'static'或'dynamic'"
            state_map[state]["img_type"] = param["img_type"]

            if param["img_type"] == "dynamic":
                self._configure_dynamic_state(state_map[state], param)
            if "show_size" in param:
                self._configure_show_size(state_map[state], param)
            self._configure_alpha_and_colorkey(state_map[state], param)
        return state_map

    def _configure_dynamic_state(self, state_config: dict, param: dict):
        """配置动态图片状态"""
        assert "rows" in param and "columns" in param, \
            "动态图片必须指定rows和columns"
        assert isinstance(param["rows"], int) and param["rows"] > 0, \
            "rows必须是大于0的整数"
        assert isinstance(param["columns"], int) and param["columns"] > 0, \
            "columns必须是大于0的整数"
        assert "repeat_count" in param, "动态图片必须指定repeat_count"
        assert isinstance(param["repeat_count"], int) and param["repeat_count"] >= 0, \
            "repeat_count必须是大于等于0的整数"

        state_config["rows"] = param["rows"]
        state_config["columns"] = param["columns"]
        state_config["repeat_count"] = param["repeat_count"]
        state_config["frame"] = 0

        rect = state_config["img"].get_rect()
        state_config["frame_width"] = rect.width // param["columns"]
        state_config["frame_height"] = rect.height // param["rows"]
        state_config["last_frame"] = param["rows"] * param["columns"] - 1
        state_config["play_count"] = 0
        state_config["frame_interval_time"] = param.get("frame_interval_time", None)

    def _configure_show_size(self, state_config: dict, param: dict):
        """配置显示尺寸"""
        show_size = param["show_size"]
        assert isinstance(show_size, tuple) and len(show_size) == 2, \
            "show_size必须是包含两个元素的元组"
        assert isinstance(show_size[0], int) and show_size[0] > 0, \
            "show_size宽度必须是大于0的整数"
        assert isinstance(show_size[1], int) and show_size[1] > 0, \
            "show_size高度必须是大于0的整数"

        if state_config["img_type"] == "static":
            rect = state_config["img"].get_rect()
            if rect.size != show_size:
                state_config["img"] = pygame.transform.scale(state_config["img"], show_size)
        else:
            current_size = (state_config["frame_width"], state_config["frame_height"])
            if current_size != show_size:
                state_config["img"] = pygame.transform.scale(
                    state_config["img"],
                    (show_size[0] * state_config["columns"], show_size[1] * state_config["rows"])
                )
                state_config["frame_width"], state_config["frame_height"] = show_size

    def _configure_alpha_and_colorkey(self, state_config: dict, param: dict):
        """配置透明度和透明颜色键"""
        alpha = param.get("alpha", False)
        assert isinstance(alpha, bool), "alpha必须是布尔值"
        if alpha:
            state_config["img"] = state_config["img"].convert_alpha()
        else:
            state_config["img"] = state_config["img"].convert()

        if "colorkey" in param:
            colorkey = param["colorkey"]
            assert isinstance(colorkey, tuple) and len(colorkey) == 3, \
                "colorkey必须是包含三个元素的元组"
            assert all(isinstance(c, int) and 0 <= c <= 255 for c in colorkey), \
                "colorkey的每个通道必须是0-255之间的整数"
            state_config["img"].set_colorkey(colorkey)

    def update(self):
        """
        更新动画状态
        根据当前状态更新显示的图像，并处理状态切换逻辑
        """
        assert self.state in self.state_map, "当前状态必须在状态映射中定义"
        setting = self.state_map[self.state]

        if self.is_starting:
            self.start_time = pygame.time.get_ticks()
            if self.state_start:
                self.state_start(self)
            self.is_starting = False

        if setting["img_type"] == "static":
            self._update_static_state(setting)
        else:
            self._update_dynamic_state(setting)

    def _update_static_state(self, setting: dict):
        """更新静态图片状态"""
        if self.before_update:
            self.before_update(self)

        self.image = setting["img"]
        self.rect = self.image.get_rect()
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)

        if self.after_update:
            self.after_update(self)

        if self.state_end:
            self.state_end(self)

    def _update_dynamic_state(self, setting: dict):
        """更新动态图片状态"""
        if self.before_update:
            self.before_update(self)

        if setting["frame_interval_time"]:
            self._calculate_frame_by_time(setting)

        frame_x = setting["frame"] % setting["columns"] * setting["frame_width"]
        frame_y = setting["frame"] // setting["columns"] * setting["frame_height"]
        rect = pygame.Rect(frame_x, frame_y, setting["frame_width"], setting["frame_height"])
        self.image = setting["img"].subsurface(rect)

        self.rect = pygame.Rect(0, 0, setting["frame_width"], setting["frame_height"])
        self.rect = Anchor.set_rect(self.rect, self.x, self.y, self.anchor)

        if self.after_update:
            self.after_update(self)

        self._advance_frame(setting)

    def _calculate_frame_by_time(self, setting: dict):
        """根据时间计算当前帧"""
        cur_time = pygame.time.get_ticks()
        passed_time = cur_time - self.start_time

        if setting["repeat_count"] == 0:
            setting["frame"] = (passed_time // setting["frame_interval_time"]) % (setting["last_frame"] + 1)
        elif setting["repeat_count"] == 1:
            setting["frame"] = passed_time // setting["frame_interval_time"]
            if setting["frame"] > setting["last_frame"]:
                setting["frame"] = setting["last_frame"]
        else:
            total_frames = passed_time // setting["frame_interval_time"]
            setting["frame"] = total_frames % (setting["last_frame"] + 1)
            setting["play_count"] = total_frames // (setting["last_frame"] + 1)
            if setting["play_count"] >= setting["repeat_count"]:
                setting["frame"] = setting["last_frame"]
                setting["play_count"] = setting["repeat_count"] - 1

    def _advance_frame(self, setting: dict):
        """推进动画帧"""
        setting["frame"] += 1
        if setting["frame"] > setting["last_frame"]:
            if setting["repeat_count"] == 0:
                setting["frame"] = 0
            elif setting["repeat_count"] == 1:
                setting["frame"] = 0
                if self.state_end:
                    self.state_end(self)
            else:
                setting["frame"] = 0
                setting["play_count"] += 1
                if setting["play_count"] == setting["repeat_count"]:
                    setting["play_count"] = 0
                    if self.state_end:
                        self.state_end(self)
        if hasattr(self, "is_ending") and self.is_ending and self.state_end:
            self.state_end(self)
