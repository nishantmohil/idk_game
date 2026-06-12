import pygame

from asset_loader import blit_center, rotate_center, scaled_sprite
from bomb import Bomb
from circleshape import CircleShape
from constants import *
from shot import Shot


class Player(CircleShape):
    def __init__(self,x,y):
        super().__init__(x,y,PLAYER_RADIUS)
        self.rotation = 0
        self.cool_down = 0
        self.bomb_cooldown = 0
        self.weapon = "single"
        self.weapon_timer = 0
        self.speed_timer = 0
        self.shield_timer = 0
        self.invincible_timer = PLAYER_INVINCIBLE_SECONDS
        self.alive = True
        self.respawn_timer = 0

    def triangle(self) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        right = pygame.Vector2(0, 1).rotate(self.rotation + 90) * self.radius / 1.5
        a = self.position + forward * self.radius
        b = self.position - forward * self.radius - right
        c = self.position - forward * self.radius + right
        return [a, b, c]
    
    def draw(self,screen):
        if not self.alive:
            return

        if self.invincible_timer > 0 and int(self.invincible_timer * 10) % 2 == 0:
            return

        ship = scaled_sprite("ship.png", self.radius * 4.4)
        blit_center(screen, rotate_center(ship, 180 - self.rotation), self.position)

        if self.shield_timer > 0:
            pygame.draw.circle(screen, (88, 224, 255), self.position, self.radius + 9, 2)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            back = self.position - pygame.Vector2(0, 1).rotate(self.rotation) * self.radius
            flame = [
                back,
                back - pygame.Vector2(0, 1).rotate(self.rotation + 145) * 12,
                back - pygame.Vector2(0, 1).rotate(self.rotation - 145) * 12,
            ]
            pygame.draw.polygon(screen, (255, 146, 75), flame)

    def rotate(self, dt):
        self.rotation += PLAYER_TURN_SPEED * dt
    
    def update(self, dt: float) -> None:
        self.cool_down -= dt
        self.bomb_cooldown -= dt
        self.weapon_timer = max(0, self.weapon_timer - dt)
        self.speed_timer = max(0, self.speed_timer - dt)
        self.shield_timer = max(0, self.shield_timer - dt)
        self.invincible_timer = max(0, self.invincible_timer - dt)

        if self.weapon_timer <= 0:
            self.weapon = "single"

        if not self.alive:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.respawn()
            return

        keys = pygame.key.get_pressed()

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.rotate(-dt)
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.rotate(dt)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.thrust(dt)
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.thrust(-dt * 0.55)
        if keys[pygame.K_SPACE] and self.cool_down <= 0:
            self.shoot()
        if keys[pygame.K_x] and self.bomb_cooldown <= 0:
            self.drop_bomb()

        self.position += self.velocity * dt
        self.velocity *= PLAYER_FRICTION
        if self.velocity.length() > PLAYER_MAX_SPEED:
            self.velocity.scale_to_length(PLAYER_MAX_SPEED)
        self.wrap_position()

    def thrust(self,dt):
        speed_bonus = SPEED_POWERUP_MULTIPLIER if self.speed_timer > 0 else 1
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        self.velocity += forward * PLAYER_ACCELERATION * speed_bonus * dt

    def move(self,dt):
        self.thrust(dt)

    def shoot(self):
        self.cool_down = PLAYER_SHOOT_COOLDOWN_SECONDS
        if self.weapon == "spread":
            self.cool_down *= 0.85
            for angle in (-15, 0, 15):
                self._fire(self.rotation + angle, SHOT_RADIUS - 1, (255, 112, 220), 1)
            return
        if self.weapon == "heavy":
            self.cool_down *= 1.35
            self._fire(self.rotation, SHOT_RADIUS + 3, (255, 213, 111), 2)
            return
        self._fire(self.rotation, SHOT_RADIUS, (255, 255, 255), 1)

    def _fire(
        self,
        angle: float,
        radius: float,
        color: tuple[int, int, int],
        damage: int,
    ) -> None:
        shot = Shot(self.position.x, self.position.y, radius, color=color, damage=damage)
        velocity_vector = pygame.Vector2(0, 1)
        shot.velocity = velocity_vector.rotate(angle) * PLAYER_SHOOT_SPEED + self.velocity * 0.25

    def drop_bomb(self):
        self.bomb_cooldown = BOMB_COOLDOWN_SECONDS
        bomb = Bomb(self.position.x, self.position.y, self.velocity * 0.35)
        bomb.velocity -= pygame.Vector2(0, 1).rotate(self.rotation) * 60

    def hit(self) -> bool:
        if not self.alive or self.invincible_timer > 0:
            return False
        if self.shield_timer > 0:
            self.shield_timer = 0
            self.invincible_timer = 0.8
            return False
        self.alive = False
        self.respawn_timer = PLAYER_RESPAWN_SECONDS
        self.velocity *= 0
        return True

    def respawn(self):
        self.position = pygame.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        self.velocity *= 0
        self.rotation = 0
        self.alive = True
        self.invincible_timer = PLAYER_INVINCIBLE_SECONDS

    def apply_powerup(self, kind: str) -> str:
        if kind == "shield":
            self.shield_timer = POWERUP_DURATION_SECONDS
        elif kind == "speed":
            self.speed_timer = POWERUP_DURATION_SECONDS
        elif kind == "weapon":
            self.weapon = "spread" if self.weapon != "spread" else "heavy"
            self.weapon_timer = POWERUP_DURATION_SECONDS
        return kind

    def collides_with_asteroid(self, asteroid: CircleShape) -> bool:
        if not self.alive:
            return False
        if self.shield_timer > 0:
            return asteroid.position.distance_to(self.position) <= asteroid.radius + self.radius + 9

        points = self.triangle()
        if point_in_triangle(asteroid.position, points):
            return True
        for start, end in zip(points, points[1:] + points[:1]):
            if distance_to_segment(asteroid.position, start, end) <= asteroid.radius:
                return True
        return False


def point_in_triangle(point: pygame.Vector2, triangle: list[pygame.Vector2]) -> bool:
    a, b, c = triangle
    v0 = c - a
    v1 = b - a
    v2 = point - a
    dot00 = v0.dot(v0)
    dot01 = v0.dot(v1)
    dot02 = v0.dot(v2)
    dot11 = v1.dot(v1)
    dot12 = v1.dot(v2)
    denom = dot00 * dot11 - dot01 * dot01
    if denom == 0:
        return False
    inv = 1 / denom
    u = (dot11 * dot02 - dot01 * dot12) * inv
    v = (dot00 * dot12 - dot01 * dot02) * inv
    return u >= 0 and v >= 0 and u + v <= 1


def distance_to_segment(point: pygame.Vector2, start: pygame.Vector2, end: pygame.Vector2) -> float:
    segment = end - start
    length_squared = segment.length_squared()
    if length_squared == 0:
        return point.distance_to(start)
    t = max(0, min(1, (point - start).dot(segment) / length_squared))
    projection = start + segment * t
    return point.distance_to(projection)
