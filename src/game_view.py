# game_view.py
# Основной игровой экран. Здесь вся логика уровня: создание кирпичей,
# управление платформой, обработка столкновений и переходы между уровнями.
# Камера убрана — рендерим прямо в окно.

import os
import arcade
import pymunk
from arcade.types import LBWH
from config import *
from sprites import Paddle, Ball, Brick, asset_path
from levels import LEVELS
from particles import Particle
from storage import save_score


class GameView(arcade.View):
    def __init__(self):
        super().__init__()

        # Инициализируем состояние игры
        self.level = 0  # текущий индекс уровня
        self.score = 0  # очки игрока
        self.lives = 3  # жизни
        self.paused = False  # флаг паузы

        # Создаём физический мир pymunk.
        # Пока используем простую гравитацию (обычно 0 для арканоида)
        self.space = pymunk.Space()
        self.space.gravity = (0, 0)
        self.space.damping = DAMPING

        # Создаём объекты: платформа и мяч (внутри они создают физические тела)
        self.paddle = Paddle(self.space)
        self.ball = Ball(self.space)

        # Списки спрайтов для отрисовки
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.paddle)
        self.player_list.append(self.ball)

        self.bricks = arcade.SpriteList()  # кирпичи уровня
        self.particles = arcade.SpriteList()  # эффектные частицы при разрушении
        self.bonuses = arcade.SpriteList()  # зарезервировано для бонусов

        # Управление клавишами (включено/выключено)
        self.left_pressed = False
        self.right_pressed = False

        # Загружаем уровень (создаёт кирпичи) и фон
        self.load_level()
        bg_path = asset_path("sprites", "bg.png")
        self.bg_texture = arcade.load_texture(bg_path)

        # Загружаем звуки
        self.bounce_sound = arcade.load_sound(asset_path("sounds", "bounce.wav")) if os.path.exists(
            asset_path("sounds", "bounce.wav")) else None
        self.brick_sound = arcade.load_sound(asset_path("sounds", "brick.wav"))
        self.lose_sound = arcade.load_sound(asset_path("sounds", "lose.wav"))

        # Подготавливаем текстовые объекты для UI (обновляем текст через .text)
        self.score_text = arcade.Text(f"Score: {self.score}", 20, SCREEN_HEIGHT - 40, arcade.color.WHITE, 20,
                                      anchor_y="baseline")
        self.lives_text = arcade.Text(f"Lives: {self.lives}", SCREEN_WIDTH - 150, SCREEN_HEIGHT - 40,
                                      arcade.color.WHITE, 20, anchor_y="baseline")
        self.level_text = arcade.Text(f"Level: {self.level + 1}", SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 40,
                                      arcade.color.WHITE, 20, anchor_y="baseline")
        self.pause_text = arcade.Text("PAUSED", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, arcade.color.YELLOW, 48,
                                      anchor_x="center", anchor_y="center")

        # Настраиваем обработчик столкновений: мяч collision_type=1, кирпичи = 2
        handler = self.space.add_collision_handler(1, 2)
        handler.begin = self.on_ball_hit_brick

        # Обработчик столкновения мяча с платформой (collision_type=3)
        paddle_handler = self.space.add_collision_handler(1, 3)
        paddle_handler.begin = self.on_ball_hit_paddle

    def load_level(self):
        """
        Удаляет старые кирпичи из физического мира (если была перезагрузка уровня),
        затем создаёт новые кирпичи по шаблону уровня в LEVELS.
        """
        # Удаляем физические тела старых кирпичей (защищённо)
        for brick in list(self.bricks):
            try:
                self.space.remove(brick.body, brick.shape)
            except Exception:
                pass
        self.bricks = arcade.SpriteList()

        # Строим новую сетку кирпичей согласно LEVELS
        layout = LEVELS[self.level]
        start_y = SCREEN_HEIGHT - 150
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                if cell != "0":
                    x = 100 + col_index * (BRICK_WIDTH + 5)
                    y = start_y - row_index * (BRICK_HEIGHT + 5)
                    brick = Brick(x, y, int(cell), self.space)
                    self.bricks.append(brick)

        # Ставим мяч в стартовую позицию
        self.reset_ball()

    def reset_ball(self):
        """
        Помещает мяч в центр экрана и даёт небольшой начальный импульс.
        Вызывается при старте уровня и при потере жизни (если жизни остались).
        """
        self.ball.body.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.ball.body.velocity = (0, 0)
        impulse_x = BALL_SPEED * 80 * (1 if self.level % 2 == 0 else -1)  # Увеличено с 50 до 80
        impulse_y = -BALL_SPEED * 80  # Увеличено с 50 до 80
        try:
            self.ball.body.apply_impulse_at_local_point((impulse_x, impulse_y))
        except Exception:
            pass

    def on_ball_hit_brick(self, arbiter, space, data):
        """
        Обработчик столкновения мяча и кирпича.
        arbiter.shapes содержит формы — ищем ту, у которой collision_type == 2 (кирпич),
        уменьшаем HP кирпича, добавляем очки, создаём частицы, и удаляем кирпич при нуле HP.
        """
        brick_shape = None
        for shape in arbiter.shapes:
            if getattr(shape, "collision_type", None) == 2:
                brick_shape = shape
                break

        if brick_shape is None:
            return True

        for brick in self.bricks:
            if brick.shape == brick_shape:
                brick.hp -= 1
                self.score += brick.points

                # Звук попадания (если загружен)
                arcade.play_sound(self.brick_sound)

                # Добавляем частицы на место кирпича
                for _ in range(12):
                    self.particles.append(Particle(brick.center_x, brick.center_y, arcade.color.ORANGE))

                # Если HP кирпича исчерпан — удаляем его и выдаём дополнительные частицы
                if brick.hp <= 0:
                    try:
                        self.space.remove(brick.body, brick.shape)
                    except Exception:
                        pass
                    brick.remove_from_sprite_lists()
                    for _ in range(8):
                        self.particles.append(Particle(brick.center_x, brick.center_y, arcade.color.YELLOW))
                break

        # Возвращаем True, чтобы физика продолжила обработку столкновения
        return True

    def on_ball_hit_paddle(self, arbiter, space, data):
        """
        Обработчик столкновения мяча с платформой.
        Изменяет направление мяча в зависимости от места удара о платформу.
        """
        # Получаем точку контакта
        contact_point = arbiter.contact_point_set.points[0].point_a

        # Вычисляем относительное положение удара на платформе (-1.0 до 1.0)
        paddle_center_x = self.paddle.body.position.x
        hit_offset = (contact_point.x - paddle_center_x) / (self.paddle.width / 2)
        hit_offset = max(-1.0, min(1.0, hit_offset))  # Ограничиваем

        # Вычисляем новый угол отскока (от -60 до +60 градусов)
        import math
        angle = hit_offset * math.radians(60)

        # Сохраняем скорость мяча
        velocity = self.ball.body.velocity
        speed = math.sqrt(velocity.x ** 2 + velocity.y ** 2)
        speed = max(speed, BALL_SPEED * 80)  # Увеличено с 50 до 80

        # Новая скорость: вверх и под углом
        new_vx = speed * math.sin(angle)
        new_vy = abs(speed * math.cos(angle))  # Всегда вверх

        self.ball.body.velocity = (new_vx, new_vy)

        # Звук отскока
        if self.bounce_sound:
            arcade.play_sound(self.bounce_sound)

        return True

    def on_draw(self):
        """
        Рисование всего: фон (текстура или чёрный прямоугольник),
        все спрайты (кирпичи, игрок, мяч, частицы), а также UI текст.
        """
        self.clear()
        rect = LBWH(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        arcade.draw_texture_rect(self.bg_texture, rect, alpha=255)

        # Отрисовка игровых объектов и эффектов
        self.bricks.draw()
        self.player_list.draw()
        self.particles.draw()
        self.bonuses.draw()

        # Отрисовка UI (очки, жизни, уровень)
        self.score_text.draw()
        self.lives_text.draw()
        self.level_text.draw()

        # Если пауза — рисуем полупрозрачную накладку и надпись PAUSED
        if self.paused:
            arcade.draw_rect_filled(rect, (0, 0, 0, 150))
            self.pause_text.draw()

    def on_update(self, delta_time: float):
        """
        Основной игровой цикл: обработка ввода, шаг физики,
        обновление спрайтов и проверка условий (падение мяча, конец уровня).
        """
        if self.paused:
            # Если игра на паузе — не обновляем физику и логику.
            return

        # Перемещение платформы по клавишам
        if self.left_pressed:
            self.paddle.center_x -= 10
        if self.right_pressed:
            self.paddle.center_x += 10

        # Обновляем платформу (она синхронизирует тело и спрайт)
        self.paddle.update()

        # Шаг физического мира. Ограничиваем вызов try/except чтобы не падало
        try:
            self.space.step(1 / 60)
        except Exception:
            pass

        # Обновляем мяч и частицы (они управляют своими позициями)
        self.ball.update()
        self.particles.update()

        # Простая обработка отскока от верхней границы
        if self.ball.top >= SCREEN_HEIGHT:
            self.ball.body.position = (self.ball.body.position.x, SCREEN_HEIGHT - BALL_RADIUS)
            self.ball.body.velocity = (self.ball.body.velocity.x, -abs(self.ball.body.velocity.y))

        # Если мяч упал вниз — теряем жизнь
        if self.ball.bottom <= 0:
            self.lives -= 1
            arcade.play_sound(self.lose_sound)

            if self.lives <= 0:
                # Конец игры: сохраняем результат и показываем экран GameOver
                save_score(self.score)
                from game_over_view import GameOverView
                self.window.show_view(GameOverView(self.score))
                return
            else:
                # Если жизни остались — просто рестартуем мяч
                self.reset_ball()

        # Если на текущем уровне не осталось кирпичей — переход на следующий уровень
        if len(self.bricks) == 0:
            self.level += 1
            if self.level >= len(LEVELS):
                # Все уровни пройдены — считаем это окончанием игры
                save_score(self.score)
                from game_over_view import GameOverView
                self.window.show_view(GameOverView(self.score))
            else:
                # Загружаем следующий уровень
                self.load_level()

        # Обновляем текстовые объекты UI
        self.score_text.text = f"Score: {self.score}"
        self.lives_text.text = f"Lives: {self.lives}"
        self.level_text.text = f"Level: {self.level + 1}"

        # Поддерживаем минимальную скорость мяча — если он слишком медленный, даём толчок
        vel = self.ball.body.velocity
        try:
            length = vel.length
        except Exception:
            try:
                length = (vel[0] ** 2 + vel[1] ** 2) ** 0.5
            except Exception:
                length = 0
        if length < 160:  # Увеличено с 100 до 160
            self.ball.body.apply_impulse_at_local_point((0, -BALL_SPEED * 10))

    # ----------------- Ввод -----------------
    def on_key_press(self, key, modifiers):
        # Обработка нажатий клавиш: движение платформы, пауза, меню.
        if key == arcade.key.LEFT:
            self.left_pressed = True
        elif key == arcade.key.RIGHT:
            self.right_pressed = True
        elif key == arcade.key.ESCAPE:
            # Возвращаемся в меню
            from menu_view import MenuView
            self.window.show_view(MenuView())
        elif key == arcade.key.P:
            # Переключаем паузу
            self.paused = not self.paused

    def on_key_release(self, key, modifiers):
        # Отпускание клавиш — прекращаем движение
        if key == arcade.key.LEFT:
            self.left_pressed = False
        elif key == arcade.key.RIGHT:
            self.right_pressed = False

    def on_mouse_motion(self, x, y, dx, dy):
        # Перемещение платформы мышью: платформа следует за курсором по X.
        self.paddle.center_x = x