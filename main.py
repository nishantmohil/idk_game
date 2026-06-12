import random
import sys
from pathlib import Path

import pygame

from asteroid import Asteroid
from asteroidfield import AsteroidField
from bomb import Bomb
from constants import *
from effects import Particle, burst
from logger import log_event, log_state
from player import Player
from powerup import POWERUP_COLORS, PowerUp
from shot import Shot


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Asteroids: Neon Drift")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    big_font = pygame.font.Font(None, 72)

    background = load_background()

    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()
    bombs = pygame.sprite.Group()
    powerups = pygame.sprite.Group()

    AsteroidField.containers = (updatable,)
    Player.containers = (updatable, drawable)
    Asteroid.containers = (asteroids, updatable, drawable)
    Shot.containers = (shots, updatable, drawable)
    Bomb.containers = (bombs, updatable, drawable)
    PowerUp.containers = (powerups, updatable, drawable)
    Particle.containers = (updatable, drawable)

    player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
    asteroid_field = AsteroidField()
    score = 0
    lives = PLAYER_STARTING_LIVES
    game_over = False
    dt = 0.0

    while True:
        log_state()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and game_over:
                for group in (updatable, drawable, asteroids, shots, bombs, powerups):
                    group.empty()
                player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                asteroid_field = AsteroidField()
                score = 0
                lives = PLAYER_STARTING_LIVES
                game_over = False

        if not game_over:
            updatable.update(dt)

            for asteroid in list(asteroids):
                if player.collides_with_asteroid(asteroid):
                    burst(player.position, 26, (120, 228, 255), (80, 260), (2, 5), (0.25, 0.65))
                    asteroid.split()
                    if player.hit():
                        lives -= 1
                        log_event("player_hit", lives=lives)
                        if lives <= 0:
                            game_over = True
                            player.kill()

            for asteroid in list(asteroids):
                for shot in list(shots):
                    if asteroid.collides_with(shot):
                        log_event("asteroid_shot")
                        score += score_for_asteroid(asteroid)
                        burst(asteroid.position, 18, (255, 205, 118), (70, 250), (2, 5), (0.2, 0.6))
                        maybe_drop_powerup(asteroid.position)
                        asteroid.split()
                        shot.kill()
                        break

            for bomb in list(bombs):
                if bomb.exploded and not bomb.processed:
                    bomb.processed = True
                    burst(bomb.position, 45, (255, 162, 83), (140, 420), (2, 7), (0.25, 0.75))
                    for asteroid in list(asteroids):
                        if asteroid.position.distance_to(bomb.position) <= bomb.radius + asteroid.radius:
                            score += score_for_asteroid(asteroid)
                            maybe_drop_powerup(asteroid.position, bonus=0.08)
                            asteroid.split()

            for powerup in list(powerups):
                if powerup.collides_with(player):
                    applied = player.apply_powerup(powerup.kind)
                    if applied == "life":
                        lives += 1
                    elif applied == "bomb":
                        player.bomb_cooldown = 0
                    log_event("powerup_pickup", kind=powerup.kind)
                    burst(powerup.position, 16, POWERUP_COLORS[powerup.kind], (80, 260), (2, 5), (0.2, 0.55))
                    powerup.kill()

        screen.blit(background, (0, 0))
        for item in drawable:
            item.draw(screen)
        draw_hud(screen, font, score, lives, player, game_over, big_font)
        pygame.display.flip()
        dt = clock.tick(60) / 1000


def load_background() -> pygame.Surface:
    path = Path(__file__).parent / BACKGROUND_IMAGE
    if path.exists():
        image = pygame.image.load(path).convert()
        return pygame.transform.smoothscale(image, (SCREEN_WIDTH, SCREEN_HEIGHT))

    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    surface.fill((5, 8, 18))
    for _ in range(180):
        pos = (random.randrange(SCREEN_WIDTH), random.randrange(SCREEN_HEIGHT))
        shade = random.randrange(90, 230)
        surface.set_at(pos, (shade, shade, shade))
    return surface


def score_for_asteroid(asteroid: Asteroid) -> int:
    return int(120 - asteroid.radius)


def maybe_drop_powerup(position: pygame.Vector2, bonus: float = 0) -> None:
    if random.random() <= POWERUP_DROP_CHANCE + bonus:
        kind = random.choice(["shield", "speed", "weapon", "life", "bomb"])
        PowerUp(position.x, position.y, kind)


def draw_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    score: int,
    lives: int,
    player: Player,
    game_over: bool,
    big_font: pygame.font.Font,
) -> None:
    lines = [
        f"Score {score}",
        f"Lives {lives}",
        f"Weapon {player.weapon}",
    ]
    if player.shield_timer > 0:
        lines.append("Shield")
    if player.speed_timer > 0:
        lines.append("Speed")
    for index, line in enumerate(lines):
        text = font.render(line, True, (224, 232, 244))
        screen.blit(text, (18, 16 + index * 28))

    hint = font.render("W/S thrust  A/D turn  Space fire  X bomb", True, (132, 146, 168))
    screen.blit(hint, (SCREEN_WIDTH - hint.get_width() - 18, 18))

    if game_over:
        title = big_font.render("GAME OVER", True, (255, 120, 120))
        restart = font.render("Press R to restart", True, (224, 232, 244))
        screen.blit(title, ((SCREEN_WIDTH - title.get_width()) / 2, SCREEN_HEIGHT / 2 - 70))
        screen.blit(restart, ((SCREEN_WIDTH - restart.get_width()) / 2, SCREEN_HEIGHT / 2))


if __name__ == "__main__":
    main()
