import sys

import pygame 
from logger import log_state,log_event
from constants import SCREEN_HEIGHT,SCREEN_WIDTH
from player import Player
from asteroid import *
from asteroidfield import *
from shot import *

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()


    AsteroidField.containers =(updatable)
    Player.containers = (updatable, drawable)
    Asteroid.containers = (asteroids, updatable, drawable)
    Shot.containers = (updatable,drawable,shots)

    player = Player(SCREEN_WIDTH / 2 ,SCREEN_HEIGHT / 2)
    asteroid_field = AsteroidField()
    dt = 0.0
    

    while True:
        log_state()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        updatable.update(dt) 

        for obj in asteroids:
            if obj.collides_with(player):
                log_event("player_hit")
                print("Game over!")
                sys.exit()
        
        for astro in asteroids:
            for bem in shots:
                if astro.collides_with(bem):
                    log_event("asteroid_shot")
                    astro.split()
                    bem.kill()

        screen.fill("black")
        for draw in drawable:
            draw.draw(screen)
        pygame.display.flip()



        dt = clock.tick(60)/1000

    



 

if __name__ == "__main__":
    main()
