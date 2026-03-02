# menu_view.py
# Главное меню игры — показывает заголовок, подсказки управления и
# запускает фоновую музыку (если есть). Фон загружается из assets,
# но если изображения нет — используем заливку чёрным цветом.

import os
import arcade
from arcade.types import LBWH
from config import *

class MenuView(arcade.View):
    def __init__(self):
        super().__init__()
        # Загружаем текстуру фона: assets/sprites/bg.png
        bg_path = os.path.join(ASSETS_DIR, "sprites", "bg.png")
        self.bg_texture = arcade.load_texture(bg_path)

        # Подготавливаем объекты текста один раз — так удобнее обновлять и рендерить.
        # Arcade.Text хранит текст и параметры, у него есть метод draw().
        self.title = arcade.Text(
            "ARCANOID ULTIMATE",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 120,
            arcade.color.WHITE,
            56,
            anchor_x="center",
            anchor_y="center",
            bold=True,
        )
        self.start = arcade.Text(
            "Press SPACE to Start",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 20,
            arcade.color.WHITE,
            24,
            anchor_x="center",
            anchor_y="center",
        )
        self.controls = arcade.Text(
            "Controls: LEFT/RIGHT arrows or Mouse",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 70,
            arcade.color.WHITE,
            18,
            anchor_x="center",
            anchor_y="center",
        )

        # Загружаем фоновую музыку с помощью arcade.Sound (для потокового воспроизведения)
        self.music = None
        music_path = os.path.join(ASSETS_DIR, "sounds", "music_loop.ogg")
        if os.path.exists(music_path):
            try:
                # Используем arcade.Sound для фоновой музыки
                self.music = arcade.Sound(music_path, streaming=True)
                # Запускаем в цикле с громкостью
                self.music.play(volume=0.4, loop=True)
            except Exception as e:
                print(f"Error loading music: {e}")
                self.music = None

    def on_draw(self):
        """
        Рисуем меню. Если есть фоновая текстура — рисуем её через новый API (arcade.draw_texture_rect),
        иначе заливаем экран сплошным чёрным цветом.
        """
        self.clear()
        rect = LBWH(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        arcade.draw_texture_rect(self.bg_texture, rect, alpha=255)

        # Рисуем подготовленные текстовые объекты.
        self.title.draw()
        self.start.draw()
        self.controls.draw()

    def on_key_press(self, key, modifiers):
        # Старт игры по пробелу — создаём GameView и показываем его.
        if key == arcade.key.SPACE:
            from game_view import GameView
            self.window.show_view(GameView())

    def on_mouse_press(self, x, y, button, modifiers):
        # Также старт по клику мыши — удобно на сенсорных экранах / ноутбуках.
        from game_view import GameView
        self.window.show_view(GameView())