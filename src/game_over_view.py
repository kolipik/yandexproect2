# game_over_view.py
# Экран завершения игры. Показывает текущий результат, лучший результат
# и список последних нескольких записей из scores.csv. Позволяет
# перезапустить игру или вернуться в меню.

import arcade
from arcade.types import LBWH
from config import *
from storage import load_scores, get_best_score

class GameOverView(arcade.View):
    def __init__(self, score):
        super().__init__()
        # Переданный результат текущей сессии
        self.score = score
        # Загружаем лучший результат и последние записи
        self.best = get_best_score()
        self.recent_scores = load_scores()[-5:]

        # Подготовка текстовых объектов для удобного отображения
        self.title = arcade.Text(
            "GAME OVER",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 100,
            arcade.color.RED,
            56,
            anchor_x="center",
            anchor_y="center",
            bold=True,
        )
        self.score_text = arcade.Text(
            f"Your Score: {self.score}",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 + 30,
            arcade.color.WHITE,
            28,
            anchor_x="center",
            anchor_y="center",
        )

        if self.best:
            # Если есть запись о лучшем результате, показываем имя и очки
            self.best_text = arcade.Text(
                f"Best: {self.best[0]} - {self.best[1]}",
                SCREEN_WIDTH / 2,
                SCREEN_HEIGHT / 2 - 20,
                arcade.color.YELLOW,
                24,
                anchor_x="center",
                anchor_y="center",
            )
        else:
            # Если данных нет, просто показываем текущий счёт как лучший
            self.best_text = arcade.Text(
                f"Best: {self.score}",
                SCREEN_WIDTH / 2,
                SCREEN_HEIGHT / 2 - 20,
                arcade.color.YELLOW,
                24,
                anchor_x="center",
                anchor_y="center",
            )

        # Подсказки для управления на экране Game Over
        self.restart = arcade.Text(
            "Press R to Restart",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 80,
            arcade.color.GRAY,
            22,
            anchor_x="center",
            anchor_y="center",
        )
        self.menu = arcade.Text(
            "Press ESC for Menu",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2 - 120,
            arcade.color.GRAY,
            22,
            anchor_x="center",
            anchor_y="center",
        )

    def on_draw(self):
        # Заливаем фон чёрным и рисуем все элементы интерфейса.
        self.clear()
        rect = LBWH(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        arcade.draw_rect_filled(rect, arcade.color.BLACK)

        self.title.draw()
        self.score_text.draw()
        self.best_text.draw()
        self.restart.draw()
        self.menu.draw()

        # Показ нескольких последних результатов прямо на экране.
        y_offset = SCREEN_HEIGHT / 2 - 180
        arcade.Text(
            "Recent Scores:",
            SCREEN_WIDTH / 2,
            y_offset,
            arcade.color.GRAY,
            18,
            anchor_x="center",
            anchor_y="center",
        ).draw()

        # Перечисляем последние записи снизу вверх
        for i, (name, sc) in enumerate(reversed(self.recent_scores)):
            arcade.Text(
                f"{name}: {sc}",
                SCREEN_WIDTH / 2,
                y_offset - 30 - i * 25,
                arcade.color.GRAY,
                16,
                anchor_x="center",
                anchor_y="center",
            ).draw()

    def on_key_press(self, key, modifiers):
        # R — перезапуск игры, ESC — возврат в меню.
        if key == arcade.key.R:
            from game_view import GameView
            self.window.show_view(GameView())
        elif key == arcade.key.ESCAPE:
            from menu_view import MenuView
            self.window.show_view(MenuView())