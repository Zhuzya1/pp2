# Window & Grid
WIDTH, HEIGHT = 800, 600
CELL = 20
GRID_W = WIDTH // CELL
GRID_H = HEIGHT // CELL

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
LIGHT_GRAY = (180, 180, 180)
RED = (200, 0, 0)
DARK_RED = (120, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 120, 255)
YELLOW = (240, 220, 0)
PURPLE = (180, 0, 255)
ORANGE = (255, 140, 0)
CYAN = (0, 220, 220)

# Game
FPS = 60
BASE_SPEED = 8           # moves per second at level 1
SPEED_INCREMENT = 1.5
FOODS_PER_LEVEL = 4

# Food weights
FOOD_POINTS = {
    "normal": 10,
    "bonus": 25,      # weighted food
    "timed": 15,      # disappears
}
FOOD_TIMED_LIFETIME = 5000  # ms

# Poison
POISON_COLOR = DARK_RED
POISON_SHRINK = 2

# Power-ups
POWERUP_LIFETIME = 8000       # 8 s on field
POWERUP_EFFECT_DURATION = 5000  # 5 s active
POWERUP_TYPES = ["speed", "slow", "shield"]

# Obstacles
OBSTACLE_START_LEVEL = 3
OBSTACLE_COUNT = 12

# DB
DB_CONFIG = {
    "dbname": "snake_game",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": 5432,
}
