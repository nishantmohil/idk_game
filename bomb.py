import pygame

from circleshape import CircleShape
from constants import BOMB_EXPLOSION_RADIUS, BOMB_FUSE_SECONDS, BOMB_RADIUS


class Bomb(CircleShape):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(self, x: float, y: float, velocity: pygame.Vector2) -> None:
        super().__init__(x, y, BOMB_RADIUS)
        self.velocity = pygame.Vector2(velocity)
        self.fuse = BOMB_FUSE_SECONDS
        self.exploded = False
        self.processed = False
        self.explosion_timer = 0.18

    def update(self, dt: float) -> None:
        if self.exploded:
            self.explosion_timer -= dt
            if self.explosion_timer <= 0:
                self.kill()
            return

        self.position += self.velocity * dt
        self.velocity *= 0.99
        self.wrap_position()
        self.fuse -= dt
        if self.fuse <= 0:
            self.explode()

    def explode(self) -> None:
        self.exploded = True
        self.radius = BOMB_EXPLOSION_RADIUS
        self.velocity *= 0

    def draw(self, screen: pygame.Surface) -> None:
        if self.exploded:
            pygame.draw.circle(screen, (255, 218, 128), self.position, self.radius, 3)
            pygame.draw.circle(screen, (255, 118, 74), self.position, self.radius * 0.55, 2)
            return

        pulse = int(60 * max(0.0, self.fuse / BOMB_FUSE_SECONDS))
        pygame.draw.circle(screen, (255, 201, 89), self.position, self.radius)
        pygame.draw.circle(screen, (255, 80 + pulse, 76), self.position, self.radius, 2)
