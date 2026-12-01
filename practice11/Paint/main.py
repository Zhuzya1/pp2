import pygame
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint - Practice 11")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 18)

# --- Настройки кисти ---
brush_radius = 5
brush_color = (0, 0, 0)
tool = "brush"

# --- Переменные для фигур ---
start_pos = None
preview_pos = None

canvas = pygame.Surface((WIDTH, HEIGHT))
canvas.fill((255, 255, 255))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            # Выбор инструмента
            if event.key == pygame.K_b: tool = "brush"
            elif event.key == pygame.K_r: tool = "rect"
            elif event.key == pygame.K_c: tool = "circle"
            elif event.key == pygame.K_e: tool = "eraser"
            
            # [PRACTICE 11] Новые фигуры
            elif event.key == pygame.K_s: tool = "square"      # Квадрат
            elif event.key == pygame.K_t: tool = "rtriangle"   # Прямоугольный треугольник
            elif event.key == pygame.K_y: tool = "etriangle"   # Равносторонний треугольник
            elif event.key == pygame.K_u: tool = "rhombus"     # Ромб
            
            # Выбор цвета
            elif event.key == pygame.K_1: brush_color = (0, 0, 0)
            elif event.key == pygame.K_2: brush_color = (255, 0, 0)
            elif event.key == pygame.K_3: brush_color = (0, 200, 0)
            elif event.key == pygame.K_4: brush_color = (0, 0, 255)
            
            # Размер кисти
            elif event.key == pygame.K_LEFTBRACKET: brush_radius = max(1, brush_radius - 1)
            elif event.key == pygame.K_RIGHTBRACKET: brush_radius = min(50, brush_radius + 1)
            elif event.key == pygame.K_ESCAPE: running = False

        # Нажатие мыши
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if tool == "brush":
                pygame.draw.circle(canvas, brush_color, event.pos, brush_radius)
            elif tool == "eraser":
                pygame.draw.circle(canvas, (255, 255, 255), event.pos, brush_radius)
            else:
                start_pos = event.pos

        # Отпускание мыши (отрисовка фигур)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if start_pos:
                if tool == "rect":
                    rect = pygame.Rect(start_pos, (event.pos[0] - start_pos[0], event.pos[1] - start_pos[1]))
                    rect.normalize()
                    pygame.draw.rect(canvas, brush_color, rect, 2)
                
                # [PRACTICE 11] Отрисовка квадрата
                elif tool == "square":
                    dx = abs(event.pos[0] - start_pos[0])
                    dy = abs(event.pos[1] - start_pos[1])
                    side = min(dx, dy)
                    x = min(start_pos[0], event.pos[0])
                    y = min(start_pos[1], event.pos[1])
                    pygame.draw.rect(canvas, brush_color, (x, y, side, side), 2)
                
                # [PRACTICE 11] Прямоугольный треугольник (прямой угол в start_pos)
                elif tool == "rtriangle":
                    points = [start_pos, (start_pos[0], event.pos[1]), event.pos]
                    pygame.draw.polygon(canvas, brush_color, points, 2)
                
                # [PRACTICE 11] Равносторонний треугольник
                elif tool == "etriangle":
                    dx = abs(event.pos[0] - start_pos[0])
                    h = int(dx * (3**0.5) / 2) # Высота = сторона * sqrt(3)/2
                    x = min(start_pos[0], event.pos[0])
                    y = min(start_pos[1], event.pos[1])
                    points = [(x + dx//2, y), (x, y + h), (x + dx, y + h)]
                    pygame.draw.polygon(canvas, brush_color, points, 2)
                
                # [PRACTICE 11] Ромб
                elif tool == "rhombus":
                    dx = abs(event.pos[0] - start_pos[0])
                    dy = abs(event.pos[1] - start_pos[1])
                    cx = (start_pos[0] + event.pos[0]) // 2
                    cy = (start_pos[1] + event.pos[1]) // 2
                    points = [(cx, cy - dy//2), (cx + dx//2, cy), (cx, cy + dy//2), (cx - dx//2, cy)]
                    pygame.draw.polygon(canvas, brush_color, points, 2)
                
                elif tool == "circle":
                    cx = (start_pos[0] + event.pos[0]) // 2
                    cy = (start_pos[1] + event.pos[1]) // 2
                    radius = max(abs(event.pos[0] - start_pos[0]), abs(event.pos[1] - start_pos[1])) // 2
                    pygame.draw.circle(canvas, brush_color, (cx, cy), radius, 2)
                
                start_pos = None

        # Движение мыши (кисть/ластик)
        if event.type == pygame.MOUSEMOTION:
            preview_pos = event.pos
            if event.buttons[0]:
                if tool == "brush":
                    pygame.draw.circle(canvas, brush_color, event.pos, brush_radius)
                elif tool == "eraser":
                    pygame.draw.circle(canvas, (255, 255, 255), event.pos, brush_radius)

    # Отрисовка канвы
    screen.blit(canvas, (0, 0))

    # [PRACTICE 11] Preview для новых фигур (рисуем на screen поверх, чтобы не оставалось навсегда)
    if start_pos and preview_pos:
        if tool == "rect":
            rect = pygame.Rect(start_pos, (preview_pos[0] - start_pos[0], preview_pos[1] - start_pos[1]))
            rect.normalize()
            pygame.draw.rect(screen, brush_color, rect, 1)
        elif tool == "square":
            dx = abs(preview_pos[0] - start_pos[0])
            dy = abs(preview_pos[1] - start_pos[1])
            side = min(dx, dy)
            x = min(start_pos[0], preview_pos[0])
            y = min(start_pos[1], preview_pos[1])
            pygame.draw.rect(screen, brush_color, (x, y, side, side), 1)
        elif tool == "rtriangle":
            points = [start_pos, (start_pos[0], preview_pos[1]), preview_pos]
            pygame.draw.polygon(screen, brush_color, points, 1)
        elif tool == "etriangle":
            dx = abs(preview_pos[0] - start_pos[0])
            h = int(dx * (3**0.5) / 2)
            x = min(start_pos[0], preview_pos[0])
            y = min(start_pos[1], preview_pos[1])
            points = [(x + dx//2, y), (x, y + h), (x + dx, y + h)]
            pygame.draw.polygon(screen, brush_color, points, 1)
        elif tool == "rhombus":
            dx = abs(preview_pos[0] - start_pos[0])
            dy = abs(preview_pos[1] - start_pos[1])
            cx = (start_pos[0] + preview_pos[0]) // 2
            cy = (start_pos[1] + preview_pos[1]) // 2
            points = [(cx, cy - dy//2), (cx + dx//2, cy), (cx, cy + dy//2), (cx - dx//2, cy)]
            pygame.draw.polygon(screen, brush_color, points, 1)
        elif tool == "circle":
            cx = (start_pos[0] + preview_pos[0]) // 2
            cy = (start_pos[1] + preview_pos[1]) // 2
            radius = max(abs(preview_pos[0] - start_pos[0]), abs(preview_pos[1] - start_pos[1])) // 2
            pygame.draw.circle(screen, brush_color, (cx, cy), radius, 1)

    # Preview кисти
    if preview_pos and tool in ("brush", "eraser"):
        preview_color = brush_color if tool == "brush" else (255, 0, 0)
        pygame.draw.circle(screen, preview_color, preview_pos, brush_radius, 1)

    # Подсказка
    hint = font.render(
        f"Tool: {tool} | B=brush R=rect C=circle E=eraser | S=square T=rtri Y=etri U=rhombus | 1-4: color | [ ]: size",
        True, (100, 100, 100))
    screen.blit(hint, (10, HEIGHT - 25))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()