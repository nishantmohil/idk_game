import random

from circleshape import *
import math
import pygame
from constants import *
from logger import log_event

class Asteroid(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
    
    def draw(self,screen):
        pygame.draw.circle(screen,"white",self.position,self.radius)
    
    def update(self,dt):
        self.position += (self.velocity * dt)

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
        






        