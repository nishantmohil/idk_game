import random

from circleshape import *
import math
import pygame
from constants import *
from logger import log_event

class Asteroid(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        self.rotation = random.uniform(0, 360)
        self.spin = random.uniform(-45, 45)
        self.lumps = [
            random.uniform(0.72, 1.18)
            for _ in range(random.randint(9, 14))
        ]
    
    def draw(self,screen):
        points = []
        for i, scale in enumerate(self.lumps):
            angle = self.rotation + (360 / len(self.lumps)) * i
            offset = pygame.Vector2(0, -self.radius * scale).rotate(angle)
            points.append(self.position + offset)
        pygame.draw.polygon(screen, (205, 211, 219), points, LINE_WIDTH)
    
    def update(self,dt):
        self.position += (self.velocity * dt)
        self.rotation += self.spin * dt
        self.wrap_position()

    def collides_with(self, other):
        self.dist = math.dist(self.position,other.position)
        if self.dist <= self.radius + other.radius :
            return True
        else:
            return False
        
    def split(self):
        self.kill()
        if self.radius <= ASTEROID_MIN_RADIUS:
            return
        
        log_event("asteroid_split")
        new_angle = random.uniform(20,50)
        new_radus = self.radius - ASTEROID_MIN_RADIUS
        astro1 = Asteroid(self.position.x,self.position.y,new_radus)
        astro2 = Asteroid(self.position.x,self.position.y,new_radus)
        astro1.velocity = self.velocity.rotate(new_angle) * 1.2
        astro2.velocity = self.velocity.rotate(-new_angle) * 1.2
        






        
