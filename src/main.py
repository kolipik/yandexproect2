# main.py
# Точка входа в приложение. Создаёт окно и показывает меню.
# Здесь никаких сложных действий — только старт приложения.

import arcade
from config import *
from menu_view import MenuView

def main():
    # Создаём окно нужного размера и заголовка.
    # После создания окна показываем главное меню.
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    window.show_view(MenuView())
    # Запускаем главный цикл arcade.
    arcade.run()

if __name__ == "__main__":
    # При прямом запуске этого файла стартует игра.
    main()