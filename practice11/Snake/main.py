import pygame
import random
import sys

pygame.init()
WIDTH, HEIGHT = 600, 600
CELL = 30
COLS, ROWS = WIDTH // CELL, HEIGHT // CELL

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24, bold=True)

# --- Змейка ---
snake = [(COLS // 2, ROWS // 2)]
direction = (1, 0)
next_direction = (1, 0)

# --- Еда ---
def random_food():
    # Генерируем еду так, чтобы она не появлялась на змейке и за стенами
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in snake:
            return pos

food = random_food()

# [PRACTICE 11] Переменные для веса еды и таймера
food_weight = 1
food_timer = 0
FOOD_LIFETIME = 150 # еда живет 150 кадров (примерно 2.5 секунды)

# --- Очки и уровни ---
score = 0
level = 1
foods_to_next_level = 4
base_speed = 8

running = True
while running:
    # 1. События
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_UP and direction != (0, 1):
                next_direction = (0, -1)
            elif event.key == pygame.K_DOWN and direction != (0, -1):
                next_direction = (0, 1)
            elif event.key == pygame.K_LEFT and direction != (1, 0):
                next_direction = (-1, 0)
            elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                next_direction = (1, 0)

    direction = next_direction

    # [PRACTICE 11] --- Таймер исчезновения еды ---
    food_timer += 1
    if food_timer > FOOD_LIFETIME:
        # если время вышло, еда исчезает и появляется новая
        food = random_food()
        # 25% шанс, что новая еда будет бонусной (вес 3)
        food_weight = random.choice([1, 1, 1, 3])
        food_timer = 0

    # 2. Новая голова
    head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

    # 3. Проверка стен
    if head[0] < 0 or head[0] >= COLS or head[1] < 0 or head[1] >= ROWS:
        print("Game over: wall")
        running = False
        continue

    # 4. Проверка столкновения с собой
    if head in snake:
        print("Game over: self")
        running = False
        continue

    # 5. Двигаем змейку
    snake.insert(0, head)

    # 6. Съели еду?
    if head == food:
        # [PRACTICE 11] Начисляем очки в зависимости от веса еды
        score += food_weight
        
        # Генерируем новую еду
        food = random_food()
        food_weight = random.choice([1, 1, 1, 3])
        food_timer = 0 # сбрасываем таймер
        
        if score % foods_to_next_level == 0:
            level += 1
    else:
        snake.pop()

    # 7. Скорость
    speed = max(3, base_speed - (level - 1))
    clock.tick(speed)

    # 8. Отрисовка
    screen.fill((30, 30, 30))

    # [PRACTICE 11] Отрисовка еды (цвет зависит от веса)
    food_color = (255, 60, 60) if food_weight == 1 else (255, 255, 0) # красная или желтая
    pygame.draw.rect(screen, food_color, (food[0] * CELL, food[1] * CELL, CELL, CELL))

    # змейка
    for i, (cx, cy) in enumerate(snake):
        color = (0, 200, 0) if i == 0 else (0, 150, 0)
        pygame.draw.rect(screen, color, (cx * CELL, cy * CELL, CELL - 1, CELL - 1))

    # счёт и уровень
    screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (10, 10))
    screen.blit(font.render(f"Level: {level}", True, (255, 255, 0)), (10, 40))

    pygame.display.flip()

pygame.quit()
sys.exit()