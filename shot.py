import pygame

from asset_loader import blit_center, rotate_center, scaled_sprite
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
        if self.damage > 1:
            pygame.draw.circle(screen,self.color,self.position,self.radius)
            pygame.draw.circle(screen,(255, 245, 190),self.position,max(1, self.radius - 3))
            return
        image = scaled_sprite("icon_bullet.png", self.radius * 5.2)
        angle = -self.velocity.as_polar()[1] if self.velocity.length_squared() > 0 else 0
        blit_center(screen, rotate_center(image, angle), self.position)

    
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
