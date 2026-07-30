import os

import pygame


class AudioManager:
    """集中管理背景音乐、音效和无音频设备时的静音降级。"""

    SOUND_FILES = {
        'attack': 'attack.wav',
        'hit': 'hit.wav',
        'boost': 'boost.wav',
        'monster_down': 'monster_down.wav',
        'success': 'success_sound.wav',
        'fail': 'fail_sound.wav',
    }

    def __init__(self, game):
        self.game = game
        self.available = False
        self.music_on = True
        self.sound_on = True
        self.volume = game.settings.DEFAULT_AUDIO_VOLUME
        self.sounds = {}
        self._initialize()

    def _initialize(self):
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            data_dir = os.path.join(self.game.working_dir, 'data')
            for name, filename in self.SOUND_FILES.items():
                self.sounds[name] = pygame.mixer.Sound(
                    os.path.join(data_dir, filename)
                )
            pygame.mixer.music.load(os.path.join(data_dir, 'background.wav'))
            self.available = True
            self._apply_volume()
            pygame.mixer.music.play(-1)
        except (pygame.error, OSError):
            self.available = False
            self.sounds.clear()

    def _apply_volume(self):
        if not self.available:
            return
        level = self.volume / 100.0
        pygame.mixer.music.set_volume(level if self.music_on else 0.0)
        for sound in self.sounds.values():
            sound.set_volume(level if self.sound_on else 0.0)

    def set_music_on(self, enabled: bool):
        self.music_on = bool(enabled)
        self._apply_volume()

    def set_sound_on(self, enabled: bool):
        self.sound_on = bool(enabled)
        self._apply_volume()

    def set_volume(self, value: int):
        self.volume = max(0, min(100, int(value)))
        self._apply_volume()

    def play(self, name: str):
        if self.available and self.sound_on and name in self.sounds:
            self.sounds[name].play()
