"""Core gameplay: traffic, obstacles, power-ups, scoring, difficulty scaling."""
import random
import pygame

LANE_COUNT = 3
ROAD_LEFT = 60
ROAD_WIDTH = 360
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT

SCREEN_W = 480
SCREEN_H = 720

COLORS = {
    "red": (220, 60, 60),
    "blue": (60, 120, 220),
    "green": (60, 180, 90),
    "yellow": (230, 200, 60),
    "purple": (160, 80, 200),
    "white": (240, 240, 240),
}

DIFFICULTY = {
    "easy":   {"traffic_gap": 110, "obstacle_gap": 130, "speed_mult": 0.8},
    "normal": {"traffic_gap": 80,  "obstacle_gap": 100, "speed_mult": 1.0},
    "hard":   {"traffic_gap": 55,  "obstacle_gap": 70,  "speed_mult": 1.3},
}


class Entity:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

    def move(self, dy):
        self.rect.y += dy

    def off_screen(self):
        return self.rect.y > SCREEN_H + 50


class Traffic(Entity):
    def __init__(self, lane):
        w, h = 42, 72
        x = ROAD_LEFT + lane * LANE_WIDTH + (LANE_WIDTH - w) // 2
        super().__init__(x, -h, w, h)
        self.color = random.choice([(200, 80, 40), (90, 90, 200), (60, 160, 160)])


class Obstacle(Entity):
    def __init__(self, lane, kind):
        self.kind = kind  # 'barrier', 'oil', 'pothole'
        if kind == "barrier":
            w, h = 56, 24
        else:
            w, h = 50, 50
        x = ROAD_LEFT + lane * LANE_WIDTH + (LANE_WIDTH - w) // 2
        super().__init__(x, -h, w, h)


class PowerUp(Entity):
    KINDS = ("nitro", "shield", "repair")

    def __init__(self, lane):
        w, h = 34, 34
        x = ROAD_LEFT + lane * LANE_WIDTH + (LANE_WIDTH - w) // 2
        super().__init__(x, -h, w, h)
        self.kind = random.choice(self.KINDS)
        self.lifetime = 600  # frames until it disappears

    def tick(self):
        self.lifetime -= 1
        return self.lifetime > 0


class RacerGame:
    FINISH_DISTANCE = 5000  # meters

    def __init__(self, screen, settings, persistence):
        self.screen = screen
        self.settings = settings
        self.persistence = persistence
        self.font = pygame.font.SysFont("arial", 20)
        self.big = pygame.font.SysFont("arial", 28, bold=True)
        self.reset("Player")

    def reset(self, username):
        self.username = username
        self.player = pygame.Rect(0, 0, 44, 72)
        self.player.centerx = SCREEN_W // 2
        self.player.bottom = SCREEN_H - 40
        self.lane = 1

        self.coins = 0
        self.score = 0
        self.distance = 0.0
        self.scroll = 0

        self.traffic = []
        self.obstacles = []
        self.powerups = []
        self.coins_on_road = []

        self.traffic_timer = 0
        self.obstacle_timer = 0
        self.powerup_timer = 0
        self.coin_timer = 0

        self.active_powerup = None
        self.powerup_time = 0
        self.shield = False

        self.game_over = False
        self.finished = False

        diff = DIFFICULTY.get(self.settings.get("difficulty", "normal"),
                              DIFFICULTY["normal"])
        self.diff = diff

    # ---------- helpers ----------
    def base_speed(self):
        # speed increases with distance (difficulty scaling)
        progress = min(self.distance / self.FINISH_DISTANCE, 1.0)
        return (6 + 6 * progress) * self.diff["speed_mult"]

    def speed(self):
        s = self.base_speed()
        if self.active_powerup == "nitro":
            s *= 1.8
        return s

    def traffic_gap(self):
        progress = min(self.distance / self.FINISH_DISTANCE, 1.0)
        return max(20, self.diff["traffic_gap"] - 30 * progress)

    def obstacle_gap(self):
        progress = min(self.distance / self.FINISH_DISTANCE, 1.0)
        return max(25, self.diff["obstacle_gap"] - 40 * progress)

    def lane_x(self, lane):
        return ROAD_LEFT + lane * LANE_WIDTH + LANE_WIDTH // 2

    def safe_to_spawn(self, rect):
        # Don't spawn on top of player or too close to bottom
        if rect.colliderect(self.player.inflate(40, 40)):
            return False
        return True

    def spawn_safe(self, factory, lane_choices=None):
        for _ in range(5):
            lane = random.choice(lane_choices or range(LANE_COUNT))
            obj = factory(lane)
            if self.safe_to_spawn(obj.rect):
                return obj
        return None

    # ---------- update ----------
    def update(self, events):
        if self.game_over:
            return "game_over"

        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_LEFT, pygame.K_a) and self.lane > 0:
                    self.lane -= 1
                elif e.key in (pygame.K_RIGHT, pygame.K_d) and self.lane < LANE_COUNT - 1:
                    self.lane += 1

        target_x = self.lane_x(self.lane) - self.player.width // 2
        self.player.x += (target_x - self.player.x) * 0.25

        spd = self.speed()
        self.distance += spd * 0.05
        self.scroll = (self.scroll + spd) % 40

        if self.distance >= self.FINISH_DISTANCE:
            self.finished = True
            self.game_over = True
            self._finalize()
            return "game_over"

        # Spawn logic (difficulty scaling via gaps)
        self.traffic_timer += 1
        if self.traffic_timer > self.traffic_gap():
            self.traffic_timer = 0
            t = self.spawn_safe(Traffic)
            if t:
                self.traffic.append(t)

        self.obstacle_timer += 1
        if self.obstacle_timer > self.obstacle_gap():
            self.obstacle_timer = 0
            kind = random.choice(["barrier", "oil", "pothole"])
            o = self.spawn_safe(lambda lane: Obstacle(lane, kind))
            if o:
                self.obstacles.append(o)

        self.powerup_timer += 1
        if self.powerup_timer > 260:
            self.powerup_timer = 0
            p = self.spawn_safe(PowerUp)
            if p:
                self.powerups.append(p)

        self.coin_timer += 1
        if self.coin_timer > 45:
            self.coin_timer = 0
            lane = random.randrange(LANE_COUNT)
            w = 24
            x = self.lane_x(lane) - w // 2
            self.coins_on_road.append(pygame.Rect(x, -w, w, w))

        # Move entities
        for t in self.traffic:
            t.move(spd)
        for o in self.obstacles:
            o.move(spd)
        for p in self.powerups:
            p.move(spd)
        for c in self.coins_on_road:
            c.y += spd

        self.traffic = [t for t in self.traffic if not t.off_screen()]
        self.obstacles = [o for o in self.obstacles if not o.off_screen()]
        self.powerups = [p for p in self.powerups if not p.off_screen() and p.tick()]
        self.coins_on_road = [c for c in self.coins_on_road if c.y < SCREEN_H + 30]

        # Collisions
        for c in self.coins_on_road[:]:
            if self.player.colliderect(c):
                self.coins_on_road.remove(c)
                self.coins += 1
                self.score += 10

        for p in self.powerups[:]:
            if self.player.colliderect(p.rect):
                self.powerups.remove(p)
                self._activate_powerup(p.kind)

        for t in self.traffic[:]:
            if self.player.colliderect(t.rect):
                if not self._absorb_hit():
                    self.game_over = True
                    self._finalize()
                    return "game_over"
                else:
                    self.traffic.remove(t)

        for o in self.obstacles[:]:
            if self.player.colliderect(o.rect):
                if o.kind == "oil":
                    # slow down briefly (represented by score penalty)
                    self.score = max(0, self.score - 5)
                    self.obstacles.remove(o)
                elif not self._absorb_hit():
                    self.game_over = True
                    self._finalize()
                    return "game_over"
                else:
                    self.obstacles.remove(o)

        # Power-up timer
        if self.active_powerup:
            self.powerup_time -= 1
            if self.powerup_time <= 0:
                if self.active_powerup == "shield":
                    self.shield = False
                self.active_powerup = None

        self._draw()
        return None

    def _activate_powerup(self, kind):
        # Rule: only one active at a time (except shield stacks as a hit-absorber)
        if kind == "shield":
            self.active_powerup = "shield"
            self.powerup_time = 10**9  # until hit
            self.shield = True
            self.score += 5
        elif kind == "nitro":
            self.active_powerup = "nitro"
            self.powerup_time = 180  # 3 seconds at 60 FPS
            self.score += 5
        elif kind == "repair":
            self.score += 15
            # clears one obstacle currently on screen
            if self.obstacles:
                self.obstacles.pop(0)
            # "restore one crash" — grant shield
            if not self.shield:
                self.active_powerup = "shield"
                self.powerup_time = 10**9
                self.shield = True

    def _absorb_hit(self):
        if self.shield:
            self.shield = False
            self.active_powerup = None
            self.powerup_time = 0
            return True
        return False

    def _finalize(self):
        self.score += int(self.distance)
        self.persistence.save_score(self.username, self.score, self.distance)

    # ---------- draw ----------
    def _draw(self):
        s = self.screen
        s.fill((40, 40, 50))

        # Road
        pygame.draw.rect(s, (70, 70, 80), (ROAD_LEFT, 0, ROAD_WIDTH, SCREEN_H))
        for lane in range(1, LANE_COUNT):
            x = ROAD_LEFT + lane * LANE_WIDTH
            y = int(self.scroll) - 40
            while y < SCREEN_H:
                pygame.draw.rect(s, (200, 200, 200), (x - 2, y, 4, 20))
                y += 40

        # Coins
        for c in self.coins_on_road:
            pygame.draw.circle(s, (250, 210, 60), c.center, c.width // 2)
            pygame.draw.circle(s, (180, 140, 20), c.center, c.width // 2, 2)

        # Obstacles
        for o in self.obstacles:
            if o.kind == "barrier":
                pygame.draw.rect(s, (230, 120, 40), o.rect)
                pygame.draw.rect(s, (120, 60, 20), o.rect, 2)
            elif o.kind == "oil":
                pygame.draw.ellipse(s, (20, 20, 20), o.rect)
            else:  # pothole
                pygame.draw.ellipse(s, (30, 30, 30), o.rect)
                pygame.draw.ellipse(s, (60, 60, 60), o.rect, 2)

        # Power-ups
        for p in self.powerups:
            color = {"nitro": (80, 200, 255),
                     "shield": (100, 240, 150),
                     "repair": (250, 120, 200)}[p.kind]
            pygame.draw.rect(s, color, p.rect, border_radius=8)
            letter = {"nitro": "N", "shield": "S", "repair": "R"}[p.kind]
            txt = self.font.render(letter, True, (20, 20, 20))
            s.blit(txt, txt.get_rect(center=p.rect.center))

        # Traffic
        for t in self.traffic:
            pygame.draw.rect(s, t.color, t.rect, border_radius=6)
            pygame.draw.rect(s, (20, 20, 20), t.rect, 2, border_radius=6)

        # Player
        car_color = COLORS.get(self.settings.get("car_color", "red"), COLORS["red"])
        pygame.draw.rect(s, car_color, self.player, border_radius=8)
        pygame.draw.rect(s, (20, 20, 20), self.player, 2, border_radius=8)
        if self.shield:
            pygame.draw.rect(s, (100, 240, 150),
                             self.player.inflate(16, 16), 3, border_radius=10)

        # HUD
        hud = self.font.render(
            f"Score: {self.score}   Coins: {self.coins}   "
            f"Dist: {int(self.distance)}/{self.FINISH_DISTANCE}m",
            True, (240, 240, 240))
        s.blit(hud, (10, 10))

        if self.active_powerup:
            if self.active_powerup == "shield":
                remaining = "∞"
            else:
                remaining = str(self.powerup_time // 60 + 1)
            txt = self.big.render(
                f"{self.active_powerup.upper()} active ({remaining})",
                True, (250, 250, 120))
            s.blit(txt, (10, 40))