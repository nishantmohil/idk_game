import pygame

from circleshape import CircleShape
from constants import SCREEN_HEIGHT, SCREEN_WIDTH


class Shot(CircleShape):
    def __init__(
        self,
        x: float,
        y: float,
        radius: float,
        color: tuple[int, int, int] = (255, 255, 255),
        lifetime: float = 1.5,
        damage: int = 1,
    ) -> None:
        super().__init__(x, y, radius)
        self.color = color
        self.lifetime = lifetime
        self.damage = damage

    def draw(self, screen):
        pygame.draw.circle(screen,self.color,self.position,self.radius)

    
    def update(self, dt):
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
            return
        self.position += (self.velocity * dt)
        if (
            self.position.x < -self.radius
            or self.position.x > SCREEN_WIDTH + self.radius
            or self.position.y < -self.radius
            or self.position.y > SCREEN_HEIGHT + self.radius
        ):
            self.kill()
