import random

import pygame

from circleshape import CircleShape
from constants import POWERUP_RADIUS, POWERUP_DURATION_SECONDS


POWERUP_COLORS = {
    "shield": (94, 241, 255),
    "speed": (126, 255, 126),
    "weapon": (255, 112, 220),
    "life": (255, 104, 112),
    "bomb": (255, 210, 95),
}


class PowerUp(CircleShape):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(self, x: float, y: float, kind: str | None = None) -> None:
        super().__init__(x, y, POWERUP_RADIUS)
        self.kind = kind or random.choice(list(POWERUP_COLORS))
        self.velocity = pygame.Vector2(0, -1).rotate(random.uniform(0, 360)) * random.uniform(25, 80)
        self.life = POWERUP_DURATION_SECONDS
        self.rotation = random.uniform(0, 360)

    def update(self, dt: float) -> None:
        self.life -= dt
        if self.life <= 0:
            self.kill()
            return
        self.position += self.velocity * dt
        self.velocity *= 0.995
        self.rotation += 80 * dt
        self.wrap_position()

    def draw(self, screen: pygame.Surface) -> None:
        color = POWERUP_COLORS[self.kind]
        points = [
            self.position + pygame.Vector2(0, -self.radius).rotate(self.rotation),
            self.position + pygame.Vector2(self.radius, 0).rotate(self.rotation),
            self.position + pygame.Vector2(0, self.radius).rotate(self.rotation),
            self.position + pygame.Vector2(-self.radius, 0).rotate(self.rotation),
        ]
        pygame.draw.polygon(screen, color, points, 2)
        pygame.draw.circle(screen, color, self.position, 3)
