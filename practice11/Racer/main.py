import pygame
import random
import sys

pygame.init()
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 28, bold=True)
font_score = pygame.font.SysFont("arial", 24, bold=True)

# --- Машина игрока ---
car_w, car_h = 50, 80
car_x = WIDTH // 2 - car_w // 2
car_y = HEIGHT - 120
car_speed = 7

# --- Дорога ---
road_x = 80
road_w = WIDTH - 160
line_y = 0

# --- Монеты ---
coins = []
coin_radius = 12
coin_speed = 4
spawn_timer = 0

# --- Счёт ---
score = 0

# [PRACTICE 11] --- Враги ---
enemies = []
enemy_speed = 5
enemy_timer = 0
next_speed_up = 5  # после набора 5 монет враги ускоряются

running = True
while running:
    # 1. Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # 2. Управление (стрелки / A-D)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        car_x -= car_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        car_x += car_speed
    car_x = max(road_x, min(car_x, road_x + road_w - car_w))

    # 3. Спавн монет (раз в ~40 кадров)
    spawn_timer += 1
    if spawn_timer > 40:
        spawn_timer = 0
        coin_x = random.randint(road_x + coin_radius, road_x + road_w - coin_radius)
        
        # [PRACTICE 11] Разный вес монет: 20% шанс на золотую (вес 3), иначе обычная (вес 1)
        weight = 3 if random.random() < 0.2 else 1
        coins.append([coin_x, -coin_radius, weight])

    # [PRACTICE 11] --- Спавн врагов ---
    enemy_timer += 1
    if enemy_timer > 60: # враги появляются реже монет
        enemy_timer = 0
        enemy_x = random.randint(road_x, road_x + road_w - car_w)
        enemies.append([enemy_x, -car_h])

    # 4. Движение монет и проверка сбора
    for coin in coins[:]:
        coin[1] += coin_speed
        # столкновение с игроком
        if (abs(coin[0] - (car_x + car_w // 2)) < car_w // 2 + coin_radius and
                abs(coin[1] - (car_y + car_h // 2)) < car_h // 2 + coin_radius):
            coins.remove(coin)
            
            # [PRACTICE 11] Начисляем очки в зависимости от веса монеты
            score += coin[2]
            
            # [PRACTICE 11] Ускорение врагов при достижении N очков (N = 5)
            if score >= next_speed_up:
                enemy_speed += 1
                next_speed_up += 5 # следующее ускорение через 5 очков
                
        elif coin[1] > HEIGHT:
            coins.remove(coin)

    # [PRACTICE 11] --- Движение врагов и столкновение с игроком ---
    for enemy in enemies[:]:
        enemy[1] += enemy_speed
        # проверка пересечения прямоугольников (игрок и враг)
        if (enemy[0] < car_x + car_w and enemy[0] + car_w > car_x and
                enemy[1] < car_y + car_h and enemy[1] + car_h > car_y):
            print("Game over: crash!")
            running = False
        elif enemy[1] > HEIGHT:
            enemies.remove(enemy)

    # 5. Отрисовка
    screen.fill((40, 160, 40))
    pygame.draw.rect(screen, (60, 60, 60), (road_x, 0, road_w, HEIGHT))

    # разметка
    line_y = (line_y + 6) % 60
    for y in range(-60, HEIGHT, 60):
        pygame.draw.rect(screen, (255, 255, 255), (WIDTH // 2 - 4, y + line_y, 8, 30))

    # [PRACTICE 11] Отрисовка монет (разный цвет)
    for coin in coins:
        color = (255, 215, 0) if coin[2] == 1 else (255, 100, 0) # желтая или оранжевая
        pygame.draw.circle(screen, color, (coin[0], coin[1]), coin_radius)
        pygame.draw.circle(screen, (200, 160, 0), (coin[0], coin[1]), coin_radius, 2)

    # [PRACTICE 11] Отрисовка врагов
    for enemy in enemies:
        pygame.draw.rect(screen, (0, 0, 200), (enemy[0], enemy[1], car_w, car_h))

    # машина игрока
    pygame.draw.rect(screen, (200, 0, 0), (car_x, car_y, car_w, car_h))
    pygame.draw.rect(screen, (0, 0, 0), (car_x, car_y, car_w, car_h), 2)

    # счёт
    score_text = font_score.render(f"Coins: {score}", True, (255, 255, 255))
    screen.blit(score_text, (WIDTH - score_text.get_width() - 10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()