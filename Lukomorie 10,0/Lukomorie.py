# Lukomorie.py
import pygame
import sys
from Wheel_Aprons import DiceWheel
from player_logic import PlayerLogic

pygame.init()

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1030
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Лукоморье")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
GRAY = (200, 200, 200)
PURPLE = (100, 0, 200)
BLUE = (0, 153, 255)

font_small = pygame.font.SysFont('Arial', 24)
font_medium = pygame.font.SysFont('Arial', 36)
font_large = pygame.font.SysFont('Arial', 48)
font_huge = pygame.font.SysFont('Arial', 72)

try:
    board_image = pygame.image.load("lukomorie_board1.jpg")
    board_image = pygame.transform.rotate(board_image, -90)
    board_image = pygame.transform.scale(board_image, (SCREEN_WIDTH - 300, SCREEN_HEIGHT))
except FileNotFoundError:
    print("Файл 'lukomorie_board1.jpg' не найден. Используется заглушка.")
    board_image = pygame.Surface((SCREEN_WIDTH - 300, SCREEN_HEIGHT))
    board_image.fill((34, 139, 34))
    pygame.draw.rect(board_image, BLACK, (0, 0, SCREEN_WIDTH - 300, SCREEN_HEIGHT), 2)
    text = font_medium.render("Доска Лукоморья", True, WHITE)
    board_image.blit(text, (50, 50))

player = PlayerLogic("Игрок 1")
wheel = DiceWheel(SCREEN_WIDTH - 160, SCREEN_HEIGHT // 2, 150, font_large, font_huge)

dice_result_handled = False
waiting_for_second_roll = False

INVENTORY_RECT = pygame.Rect(SCREEN_WIDTH - 280, 100, 260, 120)
BON_DISPLAY_RECT = pygame.Rect(SCREEN_WIDTH - 280, 250, 260, 60)

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and not player.in_mini_game:
            mouse_x, mouse_y = event.pos
            dist_sq = (mouse_x - wheel.center_x) ** 2 + (mouse_y - wheel.center_y) ** 2
            if dist_sq <= wheel.radius ** 2 and not wheel.is_spinning():
                if not player.skip_turn:
                    wheel.spin()
                    dice_result_handled = False
                    waiting_for_second_roll = False

    wheel.update()

    # Основное движение
    if not wheel.is_spinning() and not dice_result_handled and not player.in_mini_game and not player.skip_turn and not player.waiting_for_branch_decision and not waiting_for_second_roll:
        dice_roll = wheel.get_dice_result()
        if dice_roll != 0:
            print(f"[КУБИК] Выпало: {dice_roll}")
            player.move_step_by_step(dice_roll)
            dice_result_handled = True

    # Выбор пути на развилке
    if player.waiting_for_branch_decision and not wheel.is_spinning() and not waiting_for_second_roll:
        dice_roll = wheel.get_dice_result()
        if dice_roll != 0:
            if player.choose_path_from_dice(dice_roll):
                waiting_for_second_roll = True
                dice_result_handled = True

    # Второй бросок для шагов
    if waiting_for_second_roll and not wheel.is_spinning():
        dice_roll = wheel.get_dice_result()
        if dice_roll != 0:
            player.move_along_selected_path(dice_roll)
            waiting_for_second_roll = False
            dice_result_handled = True

    screen.fill(WHITE)
    screen.blit(board_image, (0, 0))

    # Отрисовка фишки
    if player.path_points and 0 <= player.current_path_index < len(player.path_points):
        x, y = player.path_points[player.current_path_index]
        pygame.draw.circle(screen, RED, (int(x), int(y)), 20)
        pygame.draw.circle(screen, WHITE, (int(x), int(y)), 16)
        point_number = player.current_path_index + 1
        token_label = font_small.render(str(point_number), True, BLACK)
        screen.blit(token_label, (int(x) - 8, int(y) - 10))

    wheel.draw(screen)

    # UI: Инвентарь
    pygame.draw.rect(screen, GRAY, INVENTORY_RECT, border_radius=10)
    pygame.draw.rect(screen, BLACK, INVENTORY_RECT, 2, border_radius=10)
    inv_text = font_small.render("Инвентарь:", True, BLACK)
    screen.blit(inv_text, (INVENTORY_RECT.x + 10, INVENTORY_RECT.y + 10))
    for i, item in enumerate(player.inventory):
        item_text = font_small.render(item or "—", True, BLACK)
        screen.blit(item_text, (INVENTORY_RECT.x + 10, INVENTORY_RECT.y + 40 + i * 25))

    # UI: Боны
    pygame.draw.rect(screen, YELLOW, BON_DISPLAY_RECT, border_radius=10)
    pygame.draw.rect(screen, BLACK, BON_DISPLAY_RECT, 2, border_radius=10)
    bon_text = font_medium.render(f"Боны: {player.bon}", True, BLACK)
    screen.blit(bon_text, (BON_DISPLAY_RECT.x + 15, BON_DISPLAY_RECT.y + 15))

    # Экран выбора пути
    if player.waiting_for_branch_decision:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        panel_width = 600
        panel_height = 200
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2

        pygame.draw.rect(screen, PURPLE, (panel_x, panel_y, panel_width, panel_height), border_radius=20)
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height), 3, border_radius=20)

        title = font_large.render("РАЗВИЛКА!", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 50))
        screen.blit(title, title_rect)

        subtitle = font_medium.render("Брось кубик для выбора пути:", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 100))
        screen.blit(subtitle, subtitle_rect)

        rules = ["1-2 → Путь 1", "3-4 → Путь 2", "5-6 → Путь 3"]
        for i, rule in enumerate(rules):
            rule_text = font_small.render(rule, True, WHITE)
            rule_rect = rule_text.get_rect(center=(SCREEN_WIDTH // 2 - 100 + i * 200, panel_y + 150))
            screen.blit(rule_text, rule_rect)

    # Экран второго броска
    if waiting_for_second_roll:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        panel_width = 600
        panel_height = 150
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2

        pygame.draw.rect(screen, BLUE, (panel_x, panel_y, panel_width, panel_height), border_radius=20)
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height), 3, border_radius=20)

        title = font_large.render("ВЫБРАНО НАПРАВЛЕНИЕ!", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 40))
        screen.blit(title, title_rect)

        subtitle = font_medium.render("Брось кубик для количества шагов", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 90))
        screen.blit(subtitle, subtitle_rect)

    # Мини-игра
    if player.in_mini_game:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        _, _, _, mini_id = player.get_current_cell_info()
        mini_names = {
            3: "Кот Учёный", 4: "Сундук", 6: "Леший", 7: "Леший 2",
            8: "Гуси-Лебеди", 9: "Царевна-Лягушка", 11: "Баба-Яга",
            12: "Водяной", 13: "Баба-Яга 2", 60: "Леший 60", 61: "Леший 61"
        }
        title = mini_names.get(mini_id, f"Мини-игра #{mini_id}")
        text = font_large.render(title, True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(text, text_rect)

        prompt = font_small.render("Нажмите ЛЮБУЮ клавишу, чтобы продолжить...", True, YELLOW)
        prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(prompt, prompt_rect)

        pygame.display.flip()

        waiting = True
        while waiting:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    waiting = False
                    player.in_mini_game = False
                    next_index = player.find_next_point_with_same_mini_id(mini_id)
                    if next_index != -1:
                        player.current_path_index = next_index
                        player.after_special_branch = False
                        print(f"[МИНИ-ИГРА] Перемещение на клетку {next_index + 1}")

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()