# particles.py
# Небольшая система частиц, которые всплывают/рассыпаются при разрушении кирпича.
# Частицы — это простые SpriteCircle, у каждой есть жизнь (кол-во кадров),
# плавное уменьшение alpha и scale.

import arcade
import random
import math

class Particle(arcade.SpriteCircle):
    def __init__(self, x: float, y: float, color):
        # Случайный размер частицы — даёт разнообразие эффекта.
        radius = random.randint(3, 6)
        super().__init__(radius, color)

        # Стартовая позиция (обычно — центр разрушенного кирпича)
        self.center_x = x
        self.center_y = y

        # Случайный угол и скорость, чтобы частицы летели в разные стороны.
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.0, 8.0)
        self.change_x = speed * math.cos(angle)
        self.change_y = speed * math.sin(angle)

        # Жизнь частицы в кадрах: при нуле — удаляем.
        self.life = random.randint(30, 60)
        self.max_life = max(1, self.life)

        # Начальная прозрачность (0..255)
        self.alpha = 255

    def update(self, delta_time: float = 1 / 60):
        # Передвигаем частицу по её скорости.
        self.center_x += self.change_x
        self.center_y += self.change_y

        # Простая "гравитация": со временем вертикальная скорость уменьшается.
        self.change_y -= 0.2

        # Уменьшаем жизнь. Когда 0 — удаляем из списка спрайтов.
        self.life -= 1
        if self.life <= 0:
            self.remove_from_sprite_lists()
            return

        # Плавное уменьшение размера и прозрачности в зависимости от оставшейся жизни.
        life_ratio = max(0.0, min(1.0, self.life / self.max_life))
        # scale не падает до 0, чтобы спрайт рендерился корректно.
        self.scale = 0.4 + 0.6 * life_ratio
        self.alpha = max(0, min(255, int(255 * life_ratio)))