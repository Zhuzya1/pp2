import random
import pygame
from config import *
from db import get_personal_best


class SnakeGame:
    def __init__(self, screen, username: str, settings: dict):
        self.screen = screen
        self.username = username
        self.settings = settings
        self.font = pygame.font.SysFont("Arial", 18)
        self.big_font = pygame.font.SysFont("Arial", 28, bold=True)
        self.reset()
        self.personal_best = get_personal_best(username)

    # ---------- Setup ----------
    def reset(self):
        midx, midy = GRID_W // 2, GRID_H // 2
        self.snake = [(midx, midy), (midx - 1, midy), (midx - 2, midy)]
        self.direction = (1, 0)
        self.pending_dir = (1, 0)

        self.score = 0
        self.level = 1
        self.foods_eaten = 0
        self.game_over = False
        self.game_over_handled = False

        # Obstacles
        self.obstacles = set()

        # Food & poison
        self.food = None
        self.food_kind = "normal"
        self.food_timer = 0
        self.poison = None

        # Power-up
        self.powerup = None
        self.powerup_type = None
        self.powerup_spawn_time = 0
        self.speed_boost_end = 0
        self.slow_motion_end = 0
        self.shield_active = False

        # Timing
        self.move_interval = 1000 / BASE_SPEED
        self.last_move_time = pygame.time.get_ticks()

        self.spawn_food()
        self.spawn_poison()

    # ---------- Spawning ----------
    def occupied(self):
        occ = set(self.snake)
        occ |= self.obstacles
        if self.food:
            occ.add(self.food)
        if self.poison:
            occ.add(self.poison)
        if self.powerup:
            occ.add(self.powerup)
        return occ

    def random_free_cell(self):
        occ = self.occupied()
        free = [(x, y) for x in range(GRID_W) for y in range(GRID_H)
                if (x, y) not in occ]
        return random.choice(free) if free else None

    def spawn_food(self):
        pos = self.random_free_cell()
        if not pos:
            return
        self.food = pos
        roll = random.random()
        if roll < 0.7:
            self.food_kind = "normal"
        elif roll < 0.9:
            self.food_kind = "timed"
            self.food_timer = pygame.time.get_ticks() + FOOD_TIMED_LIFETIME
        else:
            self.food_kind = "bonus"

    def spawn_poison(self):
        if random.random() < 0.5:
            self.poison = self.random_free_cell()

    def spawn_powerup(self):
        if self.powerup is not None:
            return
        pos = self.random_free_cell()
        if not pos:
            return
        self.powerup = pos
        self.powerup_type = random.choice(POWERUP_TYPES)
        self.powerup_spawn_time = pygame.time.get_ticks()

    def generate_obstacles(self):
        if self.level < OBSTACLE_START_LEVEL:
            self.obstacles = set()
            return

        self.obstacles = set()
        attempts = 0
        target = OBSTACLE_COUNT
        # Reserve a safe zone around the head
        hx, hy = self.snake[0]
        safe = {(x, y)
                for x in range(hx - 2, hx + 3)
                for y in range(hy - 2, hy + 3)}

        while len(self.obstacles) < target and attempts < 500:
            attempts += 1
            x = random.randint(0, GRID_W - 1)
            y = random.randint(0, GRID_H - 1)
            cell = (x, y)
            if cell in safe or cell in self.snake:
                continue
            self.obstacles.add(cell)

        # Remove any that trap the snake via flood fill check
        if not self.reachable_area_ok():
            self.obstacles = set()

    def reachable_area_ok(self):
        from collections import deque
        start = self.snake[0]
        seen = {start}
        q = deque([start])
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if (0 <= nx < GRID_W and 0 <= ny < GRID_H
                        and (nx, ny) not in seen
                        and (nx, ny) not in self.obstacles):
                    seen.add((nx, ny))
                    q.append((nx, ny))
        free_cells = GRID_W * GRID_H - len(self.obstacles)
        return len(seen) >= free_cells * 0.5

    # ---------- Input ----------
    def handle_key(self, key):
        if self.game_over:
            return
        if key in (pygame.K_UP, pygame.K_w) and self.direction != (0, 1):
            self.pending_dir = (0, -1)
        elif key in (pygame.K_DOWN, pygame.K_s) and self.direction != (0, -1):
            self.pending_dir = (0, 1)
        elif key in (pygame.K_LEFT, pygame.K_a) and self.direction != (1, 0):
            self.pending_dir = (-1, 0)
        elif key in (pygame.K_RIGHT, pygame.K_d) and self.direction != (-1, 0):
            self.pending_dir = (1, 0)

    # ---------- Speed ----------
    def current_speed(self):
        now = pygame.time.get_ticks()
        base = BASE_SPEED + (self.level - 1) * SPEED_INCREMENT
        if now < self.speed_boost_end:
            base *= 1.6
        if now < self.slow_motion_end:
            base *= 0.55
        return base

    # ---------- Update ----------
    def update(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()

        # Expire timed food
        if self.food and self.food_kind == "timed" and now > self.food_timer:
            self.food = None
            self.spawn_food()

        # Expire power-up on field
        if self.powerup and now - self.powerup_spawn_time > POWERUP_LIFETIME:
            self.powerup = None
            self.powerup_type = None

        # Random spawn chance for power-up
        if self.powerup is None and random.random() < 0.002:
            self.spawn_powerup()

        # Movement
        interval = 1000 / self.current_speed()
        if now - self.last_move_time >= interval:
            self.last_move_time = now
            self.step()

    def step(self):
        self.direction = self.pending_dir
        hx, hy = self.snake[0]
        nx, ny = hx + self.direction[0], hy + self.direction[1]

        # Wall collision (with shield)
        if not (0 <= nx < GRID_W and 0 <= ny < GRID_H):
            if self.shield_active:
                self.shield_active = False
                self.direction = (0, 0)  # stop briefly
                return
            self.end_game()
            return

        # Obstacle collision
        if (nx, ny) in self.obstacles:
            if self.shield_active:
                self.shield_active = False
                return
            self.end_game()
            return

        # Self collision (allow tail move)
        body = self.snake[:-1]
        if (nx, ny) in body:
            if self.shield_active:
                self.shield_active = False
                return
            self.end_game()
            return

        self.snake.insert(0, (nx, ny))

        ate = False
        # Food
        if (nx, ny) == self.food:
            pts = FOOD_POINTS[self.food_kind]
            self.score += pts
            self.foods_eaten += 1
            self.food = None
            self.spawn_food()
            ate = True
            self.maybe_level_up()
        # Poison
        elif (nx, ny) == self.poison:
            self.poison = None
            for _ in range(POISON_SHRINK):
                if len(self.snake) > 1:
                    self.snake.pop()
            if len(self.snake) <= 1:
                self.end_game()
                return
            self.spawn_poison()
            ate = True
        # Power-up
        elif (nx, ny) == self.powerup:
            self.collect_powerup()
            ate = True

        if not ate:
            self.snake.pop()

    def maybe_level_up(self):
        new_level = 1 + self.foods_eaten // FOODS_PER_LEVEL
        if new_level > self.level:
            self.level = new_level
            self.generate_obstacles()

    def collect_powerup(self):
        now = pygame.time.get_ticks()
        t = self.powerup_type
        if t == "speed":
            self.speed_boost_end = now + POWERUP_EFFECT_DURATION
        elif t == "slow":
            self.slow_motion_end = now + POWERUP_EFFECT_DURATION
        elif t == "shield":
            self.shield_active = True
        self.powerup = None
        self.powerup_type = None

    def end_game(self):
        self.game_over = True
        self.game_over_handled = False

    # ---------- Draw ----------
    def draw(self):
        self.screen.fill(BLACK)
        if self.settings["grid_overlay"]:
            for x in range(0, WIDTH, CELL):
                pygame.draw.line(self.screen, GRAY, (x, 0), (x, HEIGHT))
            for y in range(0, HEIGHT, CELL):
                pygame.draw.line(self.screen, GRAY, (0, y), (WIDTH, y))

        # Obstacles
        for (x, y) in self.obstacles:
            pygame.draw.rect(self.screen, LIGHT_GRAY,
                             (x * CELL, y * CELL, CELL, CELL))

        # Food
        if self.food:
            color = {
                "normal": RED,
                "timed": ORANGE,
                "bonus": YELLOW,
            }[self.food_kind]
            x, y = self.food
            pygame.draw.circle(self.screen, color,
                               (x * CELL + CELL // 2, y * CELL + CELL // 2),
                               CELL // 2 - 2)

        # Poison
        if self.poison:
            x, y = self.poison
            pygame.draw.rect(self.screen, POISON_COLOR,
                             (x * CELL + 2, y * CELL + 2, CELL - 4, CELL - 4))

        # Power-up
        if self.powerup:
            color = {"speed": CYAN, "slow": PURPLE, "shield": BLUE}[self.powerup_type]
            x, y = self.powerup
            pygame.draw.rect(self.screen, color,
                             (x * CELL + 2, y * CELL + 2, CELL - 4, CELL - 4))

        # Snake
        sc = tuple(self.settings["snake_color"])
        for i, (x, y) in enumerate(self.snake):
            shade = (min(sc[0] + (i * 2), 255),
                     min(sc[1] + (i * 2), 255),
                     min(sc[2] + (i * 2), 255))
            pygame.draw.rect(self.screen, shade if i else WHITE,
                             (x * CELL, y * CELL, CELL - 1, CELL - 1))

        # HUD
        score_s = self.font.render(f"Score: {self.score}", True, WHITE)
        level_s = self.font.render(f"Level: {self.level}", True, WHITE)
        best_s = self.font.render(f"Best: {self.personal_best}", True, WHITE)
        user_s = self.font.render(f"Player: {self.username}", True, WHITE)
        self.screen.blit(score_s, (10, 10))
        self.screen.blit(level_s, (10, 35))
        self.screen.blit(best_s, (WIDTH - 220, 10))
        self.screen.blit(user_s, (WIDTH - 220, 35))

        # Active effects
        now = pygame.time.get_ticks()
        y_off = 60
        if now < self.speed_boost_end:
            t = (self.speed_boost_end - now) // 1000
            self.screen.blit(
                self.font.render(f"Speed boost {t}s", True, CYAN), (10, y_off))
            y_off += 22
        if now < self.slow_motion_end:
            t = (self.slow_motion_end - now) // 1000
            self.screen.blit(
                self.font.render(f"Slow motion {t}s", True, PURPLE), (10, y_off))
            y_off += 22
        if self.shield_active:
            self.screen.blit(
                self.font.render("Shield ready", True, BLUE), (10, y_off))