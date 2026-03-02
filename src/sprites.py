# sprites.py
# Здесь описаны игровые спрайты: Paddle (платформа), Ball (мяч) и Brick (кирпич).
# Каждый спрайт создаёт и настраивает соответствующее тело/форму pymunk, чтобы
# физика работала корректно.

import os
import arcade
import pymunk
from config import *

def asset_path(*parts):
    """
    Удобная обёртка для построения пути к файлу в папке assets.
    Пример: asset_path("sprites", "paddle.png")
    """
    return os.path.join(ASSETS_DIR, *parts)

class Paddle(arcade.Sprite):
    def __init__(self, space):
        # Загружаем изображение paddle.png
        img = asset_path("sprites", "paddle.png")
        super().__init__(img)
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT

        # Начальная позиция платформы (внизу экрана)
        self.center_x = SCREEN_WIDTH // 2
        self.center_y = 80

        # Создаём кинематическое тело в pymunk — платформа не должна падать под действием сил.
        mass = 1.0
        moment = pymunk.moment_for_box(mass, (self.width, self.height))
        self.body = pymunk.Body(mass, moment, body_type=pymunk.Body.KINEMATIC)
        self.body.position = (self.center_x, self.center_y)

        # Форма используется для упрощённой коллизии (если понадобится).
        self.shape = pymunk.Poly.create_box(self.body, (self.width, self.height))
        self.shape.elasticity = 0.0
        self.shape.friction = 0.0
        self.shape.collision_type = 3  # Для обработки столкновений с мячом

        # Добавляем тело и форму в мир
        space.add(self.body, self.shape)

    def update(self):
        # Синхронизируем позицию тела и спрайта (важно, потому что платформа двигается "вручную").
        self.body.position = (self.center_x, self.center_y)
        self.center_x = self.body.position.x
        self.center_y = self.body.position.y

        # Ограничиваем движение по краям экрана — чтобы платформа не выходила за пределы.
        if self.left < 0:
            self.left = 0
            self.body.position = (self.center_x, self.center_y)
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
            self.body.position = (self.center_x, self.center_y)

class Ball(arcade.Sprite):
    def __init__(self, space):
        # Загружаем картинку мяча
        img = asset_path("sprites", "ball.png")
        super().__init__(img)
        self.width = BALL_RADIUS * 2
        self.height = BALL_RADIUS * 2

        # Позиция мяча — по центру экрана
        self.center_x = SCREEN_WIDTH // 2
        self.center_y = SCREEN_HEIGHT // 2

        # Создаём динамическое тело и круглую форму для физики
        mass = 1.0
        radius = BALL_RADIUS
        moment = pymunk.moment_for_circle(mass, 0, radius)
        self.body = pymunk.Body(mass, moment)
        self.body.position = (self.center_x, self.center_y)

        self.shape = pymunk.Circle(self.body, radius)
        self.shape.elasticity = 1.0
        self.shape.friction = 0.0

        # collision_type=1 — мы будем перехватывать такие столкновения в GameView
        self.shape.collision_type = 1

        space.add(self.body, self.shape)

        # Дадим стартовый импульс — всё равно reset_ball перезапишет его при старте уровня
        try:
            self.body.apply_impulse_at_local_point((BALL_SPEED * 50, -BALL_SPEED * 50))
        except Exception:
            # На случай, если pymunk ещё не готов к применению импульса
            pass

    def update(self):
        # Синхронизация спрайта с положением тела
        self.center_x = self.body.position.x
        self.center_y = self.body.position.y

        # Простые правила отражения от боков и верха экрана.
        # Здесь мы принудительно корректируем позицию и скорость тела.
        if self.left <= 0:
            self.body.position = (BALL_RADIUS, self.body.position.y)
            self.body.velocity = (abs(self.body.velocity.x), self.body.velocity.y)
        if self.right >= SCREEN_WIDTH:
            self.body.position = (SCREEN_WIDTH - BALL_RADIUS, self.body.position.y)
            self.body.velocity = (-abs(self.body.velocity.x), self.body.velocity.y)
        if self.top >= SCREEN_HEIGHT:
            self.body.position = (self.body.position.x, SCREEN_HEIGHT - BALL_RADIUS)
            self.body.velocity = (self.body.velocity.x, -abs(self.body.velocity.y))

class Brick(arcade.Sprite):
    def __init__(self, x, y, hp, space):
        # Загружаем текстуру кирпича в зависимости от hp (brick_1.png, brick_2.png, brick_3.png)
        img = asset_path("sprites", f"brick_{hp}.png")
        super().__init__(img)
        self.width = BRICK_WIDTH
        self.height = BRICK_HEIGHT

        # Устанавливаем позицию и игровые параметры
        self.center_x = x
        self.center_y = y
        self.hp = hp
        self.points = hp * 20  # количество очков за разрушение

        # Статическое тело — кирпич не двигается при столкновениях
        mass = 100.0
        moment = pymunk.moment_for_box(mass, (self.width, self.height))
        self.body = pymunk.Body(mass, moment, body_type=pymunk.Body.STATIC)
        self.body.position = (x, y)
        self.shape = pymunk.Poly.create_box(self.body, (self.width, self.height))
        self.shape.elasticity = 1.0
        self.shape.friction = 0.0

        # collision_type=2 — позволит обработчику распознать кирпич
        self.shape.collision_type = 2
        space.add(self.body, self.shape)

    def take_damage(self):
        # Уменьшаем hp и возвращаем True, если кирпич уничтожен.
        self.hp -= 1
        return self.hp <= 0