"""A top-down arcade chase with locally drawn cars and scenery."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import math
import random
from dataclasses import dataclass

import pygame

# ----------------------------
# Basic settings
# ----------------------------
WIDTH, HEIGHT = 560, 760
FPS = 60

ROAD_LEFT = 92
ROAD_RIGHT = 468
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT
LANES = [ROAD_LEFT + ROAD_WIDTH * (i + 0.5) / 4 for i in range(4)]

PLAYER_W, PLAYER_H = 36, 54
ENEMY_W, ENEMY_H = 36, 50

BASE_SCROLL_SPEED = 255.0
MAX_SCROLL_SPEED = 430.0
MIN_SCROLL_SPEED = 155.0

STAGE_DISTANCE = 6500
START_TIME = 65.0

# Colors: deliberately simple retro palette.
BLACK = (8, 8, 10)
WHITE = (230, 230, 230)
GRAY = (45, 45, 50)
ROAD = (32, 32, 38)
ROAD_EDGE = (210, 210, 180)
YELLOW = (250, 220, 70)
RED = (220, 55, 45)
BLUE = (55, 150, 245)
CYAN = (100, 230, 230)
ORANGE = (250, 145, 35)
GREEN = (70, 210, 90)
PURPLE = (190, 80, 235)
BROWN = (135, 90, 55)
DARK = (20, 20, 25)


@dataclass
class Missile:
    x: float
    y: float
    dy: float
    power: int = 1

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 4), int(self.y - 14), 8, 18)

    def update(self, dt: float) -> None:
        self.y += self.dy * dt

    def draw(self, surface: pygame.Surface) -> None:
        r = self.rect()
        pygame.draw.rect(surface, YELLOW, r, border_radius=3)
        pygame.draw.rect(surface, ORANGE, (r.x + 2, r.y + r.height - 4, 4, 6))


@dataclass
class EnemyCar:
    x: float
    y: float
    speed: float
    hp: int
    kind: str = "car"
    oil_timer: float = 1.2

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - ENEMY_W / 2), int(self.y - ENEMY_H / 2), ENEMY_W, ENEMY_H)

    def update(self, dt: float, scroll_speed: float, stage: int) -> list["OilSlick"]:
        self.y += (scroll_speed - self.speed) * dt
        self.oil_timer -= dt
        oil: list[OilSlick] = []

        # Police cars sometimes drop oil.
        if self.kind == "police" and self.oil_timer <= 0 and random.random() < 0.45:
            self.oil_timer = random.uniform(1.4, 2.7)
            oil.append(OilSlick(self.x, self.y + 35, 3.0))

        # Slight lane wiggle on later stages.
        if stage >= 2 and self.kind != "truck":
            self.x += math.sin(pygame.time.get_ticks() * 0.004 + self.y * 0.02) * 28 * dt
            self.x = max(ROAD_LEFT + 25, min(ROAD_RIGHT - 25, self.x))
        return oil

    def draw(self, surface: pygame.Surface) -> None:
        r = self.rect()
        body_color = RED if self.kind == "car" else BLUE if self.kind == "police" else BROWN
        pygame.draw.rect(surface, body_color, r, border_radius=6)
        pygame.draw.rect(surface, WHITE, (r.x + 7, r.y + 7, r.w - 14, 12), border_radius=3)
        pygame.draw.rect(surface, DARK, (r.x + 4, r.bottom - 13, 8, 10))
        pygame.draw.rect(surface, DARK, (r.right - 12, r.bottom - 13, 8, 10))
        if self.kind == "police":
            pygame.draw.rect(surface, CYAN, (r.centerx - 10, r.y + 22, 8, 6))
            pygame.draw.rect(surface, RED, (r.centerx + 2, r.y + 22, 8, 6))
        if self.kind == "truck":
            pygame.draw.rect(surface, (100, 70, 40), (r.x + 4, r.y + 20, r.w - 8, r.h - 25))


@dataclass
class Obstacle:
    x: float
    y: float
    w: int
    h: int
    kind: str = "barrier"

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - self.h / 2), self.w, self.h)

    def update(self, dt: float, scroll_speed: float) -> None:
        self.y += scroll_speed * dt

    def draw(self, surface: pygame.Surface) -> None:
        r = self.rect()
        if self.kind == "cone":
            points = [(r.centerx, r.y), (r.x, r.bottom), (r.right, r.bottom)]
            pygame.draw.polygon(surface, ORANGE, points)
            pygame.draw.line(surface, WHITE, (r.x + 8, r.bottom - 8), (r.right - 8, r.bottom - 8), 3)
        else:
            pygame.draw.rect(surface, ORANGE, r, border_radius=3)
            for i in range(-20, self.w + 20, 22):
                pygame.draw.line(surface, WHITE, (r.x + i, r.bottom), (r.x + i + 20, r.y), 4)


@dataclass
class OilSlick:
    x: float
    y: float
    life: float

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 23), int(self.y - 13), 46, 26)

    def update(self, dt: float, scroll_speed: float) -> None:
        self.y += scroll_speed * dt
        self.life -= dt

    def draw(self, surface: pygame.Surface) -> None:
        r = self.rect()
        pygame.draw.ellipse(surface, BLACK, r)
        pygame.draw.ellipse(surface, (45, 45, 65), r.inflate(-10, -8))


@dataclass
class PowerUp:
    x: float
    y: float
    kind: str

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 15), int(self.y - 15), 30, 30)

    def update(self, dt: float, scroll_speed: float) -> None:
        self.y += scroll_speed * dt

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        colors = {"M": YELLOW, "W": CYAN, "R": GREEN, "S": PURPLE, "T": ORANGE}
        r = self.rect()
        pygame.draw.rect(surface, colors.get(self.kind, WHITE), r, border_radius=8)
        pygame.draw.rect(surface, BLACK, r, 2, border_radius=8)
        label = font.render(self.kind, True, BLACK)
        surface.blit(label, label.get_rect(center=r.center))


@dataclass
class Explosion:
    x: float
    y: float
    life: float = 0.35

    def update(self, dt: float, scroll_speed: float) -> None:
        self.y += scroll_speed * dt
        self.life -= dt

    def draw(self, surface: pygame.Surface) -> None:
        radius = int((0.35 - self.life) / 0.35 * 30 + 8)
        pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), radius)
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), max(4, radius // 2))


class Player:
    def __init__(self) -> None:
        self.x = WIDTH / 2
        self.y = HEIGHT - 120
        self.lives = 3
        self.score = 0
        self.distance = 0.0
        self.fire_cooldown = 0.0
        self.invincible = 1.2
        self.spin_timer = 0.0
        self.jump_timer = 0.0
        self.saw_timer = 0.0
        self.boost_timer = 0.0
        self.wing_level = 0
        self.missile_level = 1

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - PLAYER_W / 2), int(self.y - PLAYER_H / 2), PLAYER_W, PLAYER_H)

    @property
    def is_jumping(self) -> bool:
        return self.jump_timer > 0

    def reset_after_crash(self) -> None:
        self.x = WIDTH / 2
        self.y = HEIGHT - 120
        self.fire_cooldown = 0.0
        self.invincible = 1.8
        self.spin_timer = 0.0
        self.jump_timer = 0.0
        self.saw_timer = 0.0
        self.boost_timer = 0.0
        self.wing_level = 0
        self.missile_level = 1

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)
        self.invincible = max(0.0, self.invincible - dt)
        self.spin_timer = max(0.0, self.spin_timer - dt)
        self.jump_timer = max(0.0, self.jump_timer - dt)
        self.saw_timer = max(0.0, self.saw_timer - dt)
        self.boost_timer = max(0.0, self.boost_timer - dt)

        steer = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            steer -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            steer += 1

        vertical = 0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            vertical -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            vertical += 1

        if self.spin_timer > 0:
            self.x += math.sin(pygame.time.get_ticks() * 0.025) * 220 * dt
        else:
            self.x += steer * 245 * dt
            self.y += vertical * 145 * dt

        self.x = max(ROAD_LEFT + PLAYER_W / 2, min(ROAD_RIGHT - PLAYER_W / 2, self.x))
        self.y = max(HEIGHT * 0.52, min(HEIGHT - 75, self.y))

    def jump(self) -> None:
        if self.jump_timer <= 0:
            self.jump_timer = 0.58 + self.wing_level * 0.22

    def shoot(self) -> list[Missile]:
        if self.fire_cooldown > 0:
            return []
        self.fire_cooldown = max(0.12, 0.34 - self.missile_level * 0.04)
        missiles = [Missile(self.x, self.y - 35, -690, self.missile_level)]
        if self.missile_level >= 2:
            missiles.append(Missile(self.x - 12, self.y - 29, -660, self.missile_level))
            missiles.append(Missile(self.x + 12, self.y - 29, -660, self.missile_level))
        return missiles

    def draw(self, surface: pygame.Surface) -> None:
        r = self.rect()

        # Jump shadow and lifted car.
        draw_y = r.y
        if self.is_jumping:
            phase = math.sin((self.jump_timer / max(0.01, 0.58 + self.wing_level * 0.22)) * math.pi)
            pygame.draw.ellipse(surface, (0, 0, 0), (r.x + 5, r.bottom - 3, r.w - 10, 12))
            draw_y -= int(28 + 16 * phase)
            r = pygame.Rect(r.x, draw_y, r.w, r.h)

        body = RED if int(pygame.time.get_ticks() * 0.012) % 2 == 0 or self.invincible <= 0 else WHITE
        pygame.draw.rect(surface, body, r, border_radius=8)
        pygame.draw.rect(surface, BLACK, r, 2, border_radius=8)
        pygame.draw.rect(surface, CYAN, (r.x + 8, r.y + 8, r.w - 16, 13), border_radius=3)
        pygame.draw.rect(surface, DARK, (r.x + 4, r.bottom - 14, 8, 11))
        pygame.draw.rect(surface, DARK, (r.right - 12, r.bottom - 14, 8, 11))

        if self.saw_timer > 0:
            center = (r.centerx, r.y - 8)
            pygame.draw.circle(surface, WHITE, center, 15, 3)
            for angle in range(0, 360, 45):
                dx = math.cos(math.radians(angle)) * 18
                dy = math.sin(math.radians(angle)) * 18
                pygame.draw.line(surface, WHITE, center, (center[0] + dx, center[1] + dy), 2)

        if self.boost_timer > 0:
            pygame.draw.polygon(surface, ORANGE, [(r.x + 8, r.bottom), (r.x + 18, r.bottom + 24), (r.x + 22, r.bottom)])
            pygame.draw.polygon(surface, ORANGE, [(r.right - 8, r.bottom), (r.right - 18, r.bottom + 24), (r.right - 22, r.bottom)])


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Retro Road Chase")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 20, bold=True)
        self.big_font = pygame.font.SysFont("consolas", 42, bold=True)
        self.small_font = pygame.font.SysFont("consolas", 15, bold=True)
        self.reset()

    def reset(self) -> None:
        self.player = Player()
        self.stage = 1
        self.stage_time = START_TIME
        self.scroll_speed = BASE_SCROLL_SPEED
        self.road_offset = 0.0
        self.spawn_timer = 0.0
        self.obstacle_timer = 1.7
        self.enemies: list[EnemyCar] = []
        self.obstacles: list[Obstacle] = []
        self.missiles: list[Missile] = []
        self.oil: list[OilSlick] = []
        self.powerups: list[PowerUp] = []
        self.explosions: list[Explosion] = []
        self.message = "REACH THE CHECKPOINT!"
        self.message_timer = 2.3
        self.game_over = False
        self.paused = False

    def current_scroll_speed(self, keys: pygame.key.ScancodeWrapper) -> float:
        speed = BASE_SCROLL_SPEED + (self.stage - 1) * 23
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            speed += 65
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            speed -= 55
        if self.player.boost_timer > 0:
            speed += 110
        if self.player.spin_timer > 0:
            speed -= 95
        return max(MIN_SCROLL_SPEED, min(MAX_SCROLL_SPEED, speed))

    def spawn_enemy(self) -> None:
        lane = random.choice(LANES)
        kind_roll = random.random()
        if kind_roll < 0.18 + self.stage * 0.03:
            kind = "police"
            hp = 2
            speed = random.uniform(85, 145)
        elif kind_roll < 0.28:
            kind = "truck"
            hp = 3
            speed = random.uniform(60, 105)
        else:
            kind = "car"
            hp = 1
            speed = random.uniform(110, 185)
        self.enemies.append(EnemyCar(lane, -50, speed, hp, kind))

    def spawn_obstacle(self) -> None:
        if random.random() < 0.55:
            w = random.choice([48, 66, 84])
            self.obstacles.append(Obstacle(random.choice(LANES), -35, w, 22, "barrier"))
        else:
            self.obstacles.append(Obstacle(random.choice(LANES), -30, 26, 36, "cone"))

    def maybe_drop_powerup(self, x: float, y: float) -> None:
        if random.random() > 0.42:
            return
        kind = random.choices(["M", "W", "R", "S", "T"], weights=[30, 18, 18, 22, 12])[0]
        self.powerups.append(PowerUp(x, y, kind))

    def crash_player(self, penalty: float = 5.5) -> None:
        if self.player.invincible > 0 or self.player.is_jumping:
            return
        self.explosions.append(Explosion(self.player.x, self.player.y))
        self.player.lives -= 1
        self.stage_time -= penalty
        self.player.reset_after_crash()
        self.message = "CRASH! POWER-UPS LOST"
        self.message_timer = 1.6
        if self.player.lives <= 0 or self.stage_time <= 0:
            self.end_game()

    def end_game(self) -> None:
        self.game_over = True
        self.message = "GAME OVER - PRESS R"
        self.message_timer = 999

    def next_stage(self) -> None:
        bonus = int(max(0, self.stage_time) * 100)
        self.player.score += bonus
        self.stage += 1
        self.stage_time = max(45, START_TIME - (self.stage - 1) * 4)
        self.player.distance = 0
        self.missiles.clear()
        self.enemies.clear()
        self.obstacles.clear()
        self.oil.clear()
        self.powerups.clear()
        self.explosions.append(Explosion(WIDTH / 2, HEIGHT / 2, 0.45))
        self.message = f"CHECKPOINT! BONUS {bonus}"
        self.message_timer = 2.2

    def handle_collisions(self) -> None:
        player_rect = self.player.rect()

        # Missiles vs enemy cars.
        for missile in self.missiles[:]:
            mrect = missile.rect()
            hit_enemy = None
            for enemy in self.enemies:
                if mrect.colliderect(enemy.rect()):
                    hit_enemy = enemy
                    break
            if hit_enemy:
                hit_enemy.hp -= missile.power
                if missile in self.missiles:
                    self.missiles.remove(missile)
                if hit_enemy.hp <= 0:
                    self.player.score += 150 if hit_enemy.kind == "car" else 250 if hit_enemy.kind == "police" else 350
                    self.explosions.append(Explosion(hit_enemy.x, hit_enemy.y))
                    self.maybe_drop_powerup(hit_enemy.x, hit_enemy.y)
                    self.enemies.remove(hit_enemy)

        # Player vs enemies: cars slow you, saw destroys them.
        for enemy in self.enemies[:]:
            if player_rect.colliderect(enemy.rect()) and not self.player.is_jumping:
                if self.player.saw_timer > 0:
                    self.player.score += 250
                    self.explosions.append(Explosion(enemy.x, enemy.y))
                    self.maybe_drop_powerup(enemy.x, enemy.y)
                    self.enemies.remove(enemy)
                elif self.player.invincible <= 0:
                    self.player.spin_timer = 0.45
                    self.stage_time -= 1.0
                    enemy.y += 55
                    self.message = "HIT! SPEED LOST"
                    self.message_timer = 0.75

        # Player vs obstacles: obstacles are dangerous unless jumping or saw is active.
        for obstacle in self.obstacles[:]:
            if player_rect.colliderect(obstacle.rect()) and not self.player.is_jumping:
                if self.player.saw_timer > 0:
                    self.player.score += 80
                    self.explosions.append(Explosion(obstacle.x, obstacle.y))
                    self.obstacles.remove(obstacle)
                else:
                    self.crash_player()
                    if self.game_over:
                        return

        # Oil slicks spin the car.
        for slick in self.oil[:]:
            if player_rect.colliderect(slick.rect()) and not self.player.is_jumping:
                self.player.spin_timer = max(self.player.spin_timer, 1.15)
                self.stage_time -= 0.45
                self.message = "OIL!"
                self.message_timer = 0.55
                self.oil.remove(slick)

        # Pick up power-ups.
        for powerup in self.powerups[:]:
            if player_rect.colliderect(powerup.rect()):
                self.apply_powerup(powerup.kind)
                self.powerups.remove(powerup)

    def apply_powerup(self, kind: str) -> None:
        if kind == "M":
            self.player.missile_level = min(3, self.player.missile_level + 1)
            self.message = "MISSILE UP"
        elif kind == "W":
            self.player.wing_level = min(2, self.player.wing_level + 1)
            self.message = "JUMP WINGS UP"
        elif kind == "R":
            self.player.boost_timer = 7.0
            self.message = "ROCKET BOOST"
        elif kind == "S":
            self.player.saw_timer = 6.0
            self.message = "FRONT SAW"
        elif kind == "T":
            self.stage_time += 7.0
            self.message = "+TIME"
        self.player.score += 50
        self.message_timer = 1.0

    def update(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        if self.game_over:
            return

        self.scroll_speed = self.current_scroll_speed(keys)
        self.road_offset = (self.road_offset + self.scroll_speed * dt) % 80
        self.player.distance += self.scroll_speed * dt
        self.stage_time -= dt

        if self.stage_time <= 0:
            self.end_game()
            return

        if self.player.distance >= STAGE_DISTANCE + (self.stage - 1) * 900:
            self.next_stage()
            return

        self.player.update(dt, keys)

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_enemy()
            self.spawn_timer = max(0.34, random.uniform(0.75, 1.25) - self.stage * 0.07)

        self.obstacle_timer -= dt
        if self.obstacle_timer <= 0:
            self.spawn_obstacle()
            self.obstacle_timer = max(0.75, random.uniform(1.3, 2.4) - self.stage * 0.06)

        for enemy in self.enemies[:]:
            self.oil.extend(enemy.update(dt, self.scroll_speed, self.stage))
            if enemy.y > HEIGHT + 80:
                self.enemies.remove(enemy)

        for obstacle in self.obstacles[:]:
            obstacle.update(dt, self.scroll_speed)
            if obstacle.y > HEIGHT + 80:
                self.obstacles.remove(obstacle)

        for missile in self.missiles[:]:
            missile.update(dt)
            if missile.y < -40:
                self.missiles.remove(missile)

        for slick in self.oil[:]:
            slick.update(dt, self.scroll_speed)
            if slick.y > HEIGHT + 50 or slick.life <= 0:
                self.oil.remove(slick)

        for powerup in self.powerups[:]:
            powerup.update(dt, self.scroll_speed)
            if powerup.y > HEIGHT + 50:
                self.powerups.remove(powerup)

        for explosion in self.explosions[:]:
            explosion.update(dt, self.scroll_speed * 0.45)
            if explosion.life <= 0:
                self.explosions.remove(explosion)

        self.message_timer = max(0.0, self.message_timer - dt)
        self.handle_collisions()
        if self.stage_time <= 0 and not self.game_over:
            self.end_game()

    def draw_road(self) -> None:
        self.screen.fill((18, 70, 45))
        pygame.draw.rect(self.screen, ROAD, (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT))
        pygame.draw.rect(self.screen, ROAD_EDGE, (ROAD_LEFT - 8, 0, 8, HEIGHT))
        pygame.draw.rect(self.screen, ROAD_EDGE, (ROAD_RIGHT, 0, 8, HEIGHT))

        # Lane dashed lines.
        for lane_x in [ROAD_LEFT + ROAD_WIDTH / 4, ROAD_LEFT + ROAD_WIDTH / 2, ROAD_LEFT + 3 * ROAD_WIDTH / 4]:
            y = -80 + self.road_offset
            while y < HEIGHT + 80:
                pygame.draw.rect(self.screen, GRAY, (int(lane_x - 3), int(y), 6, 42), border_radius=3)
                y += 80

        # Retro roadside blocks.
        y = -70 + self.road_offset
        while y < HEIGHT + 70:
            pygame.draw.rect(self.screen, (28, 105, 60), (20, int(y), 42, 42))
            pygame.draw.rect(self.screen, (28, 105, 60), (498, int(y + 35), 42, 42))
            y += 105

    def draw_hud(self) -> None:
        score = self.font.render(f"SCORE {self.player.score:06d}", True, WHITE)
        stage = self.font.render(f"STAGE {self.stage}", True, WHITE)
        time = self.font.render(f"TIME {max(0, int(self.stage_time)):02d}", True, YELLOW if self.stage_time < 12 else WHITE)
        lives = self.font.render(f"CARS {self.player.lives}", True, WHITE)
        power = self.small_font.render(
            f"M{self.player.missile_level} W{self.player.wing_level} "
            f"S{int(self.player.saw_timer)} R{int(self.player.boost_timer)}",
            True,
            WHITE,
        )
        self.screen.blit(score, (14, 10))
        self.screen.blit(stage, (14, 36))
        self.screen.blit(time, (WIDTH - 120, 10))
        self.screen.blit(lives, (WIDTH - 120, 36))
        self.screen.blit(power, (14, HEIGHT - 26))

        # Mini checkpoint meter on the left.
        meter_x, meter_y, meter_h = 32, 110, 440
        pygame.draw.rect(self.screen, WHITE, (meter_x, meter_y, 12, meter_h), 2)
        needed = STAGE_DISTANCE + (self.stage - 1) * 900
        progress = max(0.0, min(1.0, self.player.distance / needed))
        marker_y = meter_y + meter_h - int(progress * meter_h)
        pygame.draw.rect(self.screen, RED, (meter_x - 6, marker_y - 4, 24, 8))
        pygame.draw.rect(self.screen, GREEN, (meter_x - 4, meter_y - 10, 20, 6))

        if self.message_timer > 0:
            msg = self.font.render(self.message, True, YELLOW)
            self.screen.blit(msg, msg.get_rect(center=(WIDTH / 2, 88)))

    def draw_title_or_game_over(self) -> None:
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 135))
            self.screen.blit(overlay, (0, 0))
            title = self.big_font.render("GAME OVER", True, RED)
            score = self.font.render(f"FINAL SCORE: {self.player.score}", True, WHITE)
            hint = self.font.render("Press R to restart / Esc to quit", True, YELLOW)
            self.screen.blit(title, title.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 50)))
            self.screen.blit(score, score.get_rect(center=(WIDTH / 2, HEIGHT / 2 + 4)))
            self.screen.blit(hint, hint.get_rect(center=(WIDTH / 2, HEIGHT / 2 + 42)))

    def draw(self) -> None:
        self.draw_road()
        for slick in self.oil:
            slick.draw(self.screen)
        for powerup in self.powerups:
            powerup.draw(self.screen, self.font)
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        for missile in self.missiles:
            missile.draw(self.screen)
        self.player.draw(self.screen)
        for explosion in self.explosions:
            explosion.draw(self.screen)
        self.draw_hud()
        self.draw_title_or_game_over()
        pygame.display.flip()

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_r and self.game_over:
                    self.reset()
                if not self.game_over:
                    if event.key in (pygame.K_z, pygame.K_x):
                        self.player.jump()
                    if event.key == pygame.K_SPACE:
                        self.missiles.extend(self.player.shoot())
        return True

    def run(self, max_frames=None) -> int:
        frames = 0
        while max_frames is None or frames < max_frames:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            if not self.handle_events():
                break
            self.update(dt)
            self.draw()
            frames += 1
        return frames


def run_check():
    random.seed(8)
    game = Game()
    try:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_z))
        frames = game.run(max_frames=30)
        report = {
            "frames": frames,
            "distance": round(game.player.distance, 2),
            "enemies": len(game.enemies),
            "missiles": len(game.missiles),
            "lives": game.player.lives,
            "stage": game.stage,
            "game_over": game.game_over,
        }
        if frames != 30 or game.player.distance <= 0 or not game.enemies:
            raise RuntimeError(f"Check failed: {report}")
        out = Path(__file__).parent / "outputs"
        out.mkdir(exist_ok=True)
        (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
    finally:
        pygame.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        run_check()
    else:
        try:
            Game().run()
        finally:
            pygame.quit()
