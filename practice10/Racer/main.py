import pygame
import random
import sys

pygame.init()
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 28, bold=True)

# --- Машина игрока ---
car_w, car_h = 50, 80
car_x = WIDTH // 2 - car_w // 2
car_y = HEIGHT - 120
car_speed = 7

# --- Дорога ---
road_x = 80
road_w = WIDTH - 160
line_y = 0  # для анимации разметки

# --- Монеты ---
coins = []          # список [x, y]
coin_radius = 12
coin_speed = 4
spawn_timer = 0

# --- Счёт ---
score = 0
font_score = pygame.font.SysFont("arial", 24, bold=True)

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
    # не выезжаем за дорогу
    car_x = max(road_x, min(car_x, road_x + road_w - car_w))

    # 3. Спавн монет (раз в ~40 кадров)
    spawn_timer += 1
    if spawn_timer > 40:
        spawn_timer = 0
        coin_x = random.randint(road_x + coin_radius, road_x + road_w - coin_radius)
        coins.append([coin_x, -coin_radius])

    # 4. Движение монет и проверка сбора
    for coin in coins[:]:
        coin[1] += coin_speed
        # столкновение: расстояние от центра машины до монеты
        if (abs(coin[0] - (car_x + car_w // 2)) < car_w // 2 + coin_radius and
                abs(coin[1] - (car_y + car_h // 2)) < car_h // 2 + coin_radius):
            coins.remove(coin)
            score += 1
        elif coin[1] > HEIGHT:
            coins.remove(coin)

    # 5. Отрисовка
    screen.fill((40, 160, 40))                    # трава
    pygame.draw.rect(screen, (60, 60, 60), (road_x, 0, road_w, HEIGHT))  # дорога

    # разметка (анимированная)
    line_y = (line_y + 6) % 60
    for y in range(-60, HEIGHT, 60):
        pygame.draw.rect(screen, (255, 255, 255),
                         (WIDTH // 2 - 4, y + line_y, 8, 30))

    # монеты
    for coin in coins:
        pygame.draw.circle(screen, (255, 215, 0), (coin[0], coin[1]), coin_radius)
        pygame.draw.circle(screen, (200, 160, 0), (coin[0], coin[1]), coin_radius, 2)

    # машина
    pygame.draw.rect(screen, (200, 0, 0), (car_x, car_y, car_w, car_h))
    pygame.draw.rect(screen, (0, 0, 0), (car_x, car_y, car_w, car_h), 2)

    # счёт в правом верхнем углу
    score_text = font_score.render(f"Coins: {score}", True, (255, 255, 255))
    screen.blit(score_text, (WIDTH - score_text.get_width() - 10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()