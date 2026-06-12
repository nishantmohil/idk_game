import random

import pygame


class Particle(pygame.sprite.Sprite):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(
        self,
        position: pygame.Vector2,
        velocity: pygame.Vector2,
        color: tuple[int, int, int],
        size: float,
        lifetime: float,
    ) -> None:
        super().__init__(*self.containers)
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
            return
        self.position += self.velocity * dt
        self.velocity *= 0.96

    def draw(self, screen: pygame.Surface) -> None:
        alpha = max(0.0, min(1.0, self.lifetime / self.max_lifetime))
        radius = max(1, int(self.size * alpha))
        color = tuple(max(0, min(255, int(channel * alpha))) for channel in self.color)
        pygame.draw.circle(screen, color, self.position, radius)


def burst(
    position: pygame.Vector2,
    count: int,
    color: tuple[int, int, int],
    speed: tuple[int, int],
    size: tuple[float, float],
    lifetime: tuple[float, float],
) -> None:
    for _ in range(count):
        direction = pygame.Vector2(0, -1).rotate(random.uniform(0, 360))
        Particle(
            position,
            direction * random.uniform(*speed),
            color,
            random.uniform(*size),
            random.uniform(*lifetime),
        )
