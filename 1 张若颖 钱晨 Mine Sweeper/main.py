import pygame
import sys
import os
import random

pygame.init()
pygame.mixer.init()

CELL_SIZE = 30
TOP_BAR = 50

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (192, 192, 192)
DARK_GRAY = (128, 128, 128)
LIGHT_GRAY = (224, 224, 224)
BG_COLOR = (50, 50, 60)
UNREVEALED_COLOR = (180, 180, 180)
REVEALED_COLOR = (220, 220, 220)
MINE_BG = (255, 70, 70)
FLAG_RED = (220, 40, 40)
BAR_COLOR = (40, 40, 50)
HIGHLIGHT = (100, 180, 255)


NUMBER_COLORS = {
    1: (0, 0, 255),
    2: (0, 128, 0),
    3: (255, 0, 0),
    4: (0, 0, 128),
    5: (128, 0, 0),
    6: (0, 128, 128),
    7: (0, 0, 0),
    8: (128, 128, 128),
}


DIFFICULTIES = [
    {"name": "Easy", "rows": 9, "cols": 9, "mines": 10},
    {"name": "Medium", "rows": 16, "cols": 16, "mines": 40},
    {"name": "Hard", "rows": 16, "cols": 30, "mines": 99},
]


sound_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
explosion_sound = pygame.mixer.Sound(os.path.join(sound_dir, "explosion.wav"))
click_sound = pygame.mixer.Sound(os.path.join(sound_dir, "click.wav"))
pygame.mixer.music.load(os.path.join(sound_dir, "background.wav"))




def create_empty_board(rows, cols):
    """Create empty 2D lists for the board, revealed, and flagged states."""
    board = []
    revealed = []
    flagged = []
    for i in range(rows):
        board_row = []
        revealed_row = []
        flagged_row = []
        for j in range(cols):
            board_row.append(0)
            revealed_row.append(False)
            flagged_row.append(False)
        board.append(board_row)
        revealed.append(revealed_row)
        flagged.append(flagged_row)
    return board, revealed, flagged


def place_mines(board, num_mines, exclude_row, exclude_col, rows, cols):
    """Place mines randomly on the board.
    The first click position and its neighbors are kept safe."""
    mines_placed = 0
    while mines_placed < num_mines:
        r = random.randint(0, rows - 1)
        c = random.randint(0, cols - 1)
        
        if board[r][c] == -1:
            continue
        
        if abs(r - exclude_row) <= 1 and abs(c - exclude_col) <= 1:
            continue
        board[r][c] = -1
        mines_placed += 1
    
    calculate_numbers(board, rows, cols)


def calculate_numbers(board, rows, cols):
    
    for i in range(rows):
        for j in range(cols):
            if board[i][j] != -1:
                count = 0
                
                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        ni = i + di
                        nj = j + dj
                        if 0 <= ni < rows and 0 <= nj < cols:
                            if board[ni][nj] == -1:
                                count += 1
                board[i][j] = count


def reveal_cell(board, revealed, flagged, row, col, rows, cols):
    
    
    if row < 0 or row >= rows or col < 0 or col >= cols:
        return
    
    if revealed[row][col] or flagged[row][col]:
        return

    revealed[row][col] = True

   
    if board[row][col] == 0:
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di != 0 or dj != 0:
                    reveal_cell(board, revealed, flagged,
                                row + di, col + dj, rows, cols)


def count_flags(flagged, rows, cols):
    
    count = 0
    for i in range(rows):
        for j in range(cols):
            if flagged[i][j]:
                count += 1
    return count


def check_win(revealed, rows, cols, num_mines):
  
    revealed_count = 0
    for i in range(rows):
        for j in range(cols):
            if revealed[i][j]:
                revealed_count += 1
    total = rows * cols
    return revealed_count == total - num_mines


def draw_cell(screen, board, revealed, flagged, row, col, font):
    
    x = col * CELL_SIZE
    y = TOP_BAR + row * CELL_SIZE
    rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    if revealed[row][col]:
        if board[row][col] == -1:
            
            pygame.draw.rect(screen, MINE_BG, rect)
            pygame.draw.rect(screen, DARK_GRAY, rect, 1)
            bomb = font.render("*", True, BLACK)
            screen.blit(bomb, bomb.get_rect(center=rect.center))
        else:
            
            pygame.draw.rect(screen, REVEALED_COLOR, rect)
            pygame.draw.rect(screen, (200, 200, 200), rect, 1)
            value = board[row][col]
            if value > 0:
                color = NUMBER_COLORS.get(value, BLACK)
                num_text = font.render(str(value), True, color)
                screen.blit(num_text, num_text.get_rect(center=rect.center))

    elif flagged[row][col]:
       
        pygame.draw.rect(screen, UNREVEALED_COLOR, rect)
        pygame.draw.line(screen, WHITE, (x, y), (x + CELL_SIZE - 1, y), 2)
        pygame.draw.line(screen, WHITE, (x, y), (x, y + CELL_SIZE - 1), 2)
        pygame.draw.line(screen, DARK_GRAY,
                         (x + CELL_SIZE - 1, y),
                         (x + CELL_SIZE - 1, y + CELL_SIZE - 1), 2)
        pygame.draw.line(screen, DARK_GRAY,
                         (x, y + CELL_SIZE - 1),
                         (x + CELL_SIZE - 1, y + CELL_SIZE - 1), 2)
        flag = font.render("F", True, FLAG_RED)
        screen.blit(flag, flag.get_rect(center=rect.center))

    else:
        
        pygame.draw.rect(screen, UNREVEALED_COLOR, rect)
        pygame.draw.line(screen, WHITE, (x, y), (x + CELL_SIZE - 1, y), 2)
        pygame.draw.line(screen, WHITE, (x, y), (x, y + CELL_SIZE - 1), 2)
        pygame.draw.line(screen, DARK_GRAY,
                         (x + CELL_SIZE - 1, y),
                         (x + CELL_SIZE - 1, y + CELL_SIZE - 1), 2)
        pygame.draw.line(screen, DARK_GRAY,
                         (x, y + CELL_SIZE - 1),
                         (x + CELL_SIZE - 1, y + CELL_SIZE - 1), 2)


def draw_board(screen, board, revealed, flagged, rows, cols, font):
   
    for i in range(rows):
        for j in range(cols):
            draw_cell(screen, board, revealed, flagged, i, j, font)


def draw_top_bar(screen, mines_left, timer_val, diff_name, width,
                 bar_font, small_font, hints=None, lives=None):
    """Draw the top information bar with mine count, timer, and controls."""
    pygame.draw.rect(screen, BAR_COLOR, (0, 0, width, TOP_BAR))

   
    mine_text = bar_font.render("Mines: " + str(mines_left), True, WHITE)
    screen.blit(mine_text, (10, 8))

  
    timer_text = bar_font.render("Time: " + str(timer_val), True, WHITE)
    screen.blit(timer_text, (width - timer_text.get_width() - 10, 8))

    
    diff_text = bar_font.render(diff_name, True, HIGHLIGHT)
    screen.blit(diff_text, (width // 2 - diff_text.get_width() // 2, 5))

    
    hint = small_font.render("1/2/3: Difficulty   R: Reset", True,
                             (150, 150, 150))
    screen.blit(hint, (width // 2 - hint.get_width() // 2, 30))

    hint_rect = None
    revive_rect = None

    if hints is not None and lives is not None:
        hint_x = width // 2 - diff_text.get_width() // 2 - 40
        hint_y = 15
        
        color_b = (255, 255, 50) if hints > 0 else (100, 100, 100)
        pygame.draw.circle(screen, color_b, (hint_x, hint_y - 2), 6)
        pygame.draw.rect(screen, (200, 200, 200) if hints > 0 else (80, 80, 80), (hint_x - 3, hint_y + 3, 6, 5))
        pygame.draw.line(screen, WHITE if hints > 0 else GRAY, (hint_x - 2, hint_y + 8), (hint_x + 1, hint_y + 8), 2)
        
        hint_count = bar_font.render(str(hints), True, WHITE)
        screen.blit(hint_count, (hint_x + 12, hint_y - 10))
        hint_rect = pygame.Rect(hint_x - 10, hint_y - 12, 35, 25)

        revive_x = width // 2 + diff_text.get_width() // 2 + 20
        revive_y = 15
        
        color_h = (255, 60, 60) if lives > 0 else (100, 100, 100)
        pygame.draw.circle(screen, color_h, (revive_x - 4, revive_y - 2), 5)
        pygame.draw.circle(screen, color_h, (revive_x + 4, revive_y - 2), 5)
        pygame.draw.polygon(screen, color_h, [(revive_x - 8, revive_y),
                                            (revive_x + 8, revive_y),
                                            (revive_x, revive_y + 8)])
                                            
        life_count = bar_font.render(str(lives), True, WHITE)
        screen.blit(life_count, (revive_x + 15, revive_y - 10))
        revive_rect = pygame.Rect(revive_x - 10, revive_y - 12, 35, 25)

    return hint_rect, revive_rect




def main():
    
    current_diff = 1
    config = DIFFICULTIES[current_diff]
    rows = config["rows"]
    cols = config["cols"]
    num_mines = config["mines"]

  
    win_width = cols * CELL_SIZE
    win_height = rows * CELL_SIZE + TOP_BAR
    screen = pygame.display.set_mode((win_width, win_height))
    pygame.display.set_caption("Minesweeper")

   
    cell_font = pygame.font.SysFont("Arial", 16, bold=True)
    bar_font = pygame.font.SysFont("Arial", 18, bold=True)
    small_font = pygame.font.SysFont("Arial", 12)
    big_font = pygame.font.SysFont("Arial", 36, bold=True)
    msg_font = pygame.font.SysFont("Arial", 16)

   
    board, revealed, flagged = create_empty_board(rows, cols)

   
    game_over = False
    game_won = False
    first_click = True
    timer_val = 0
    timer_started = False
    timer_start_ticks = 0
    hints = 3
    lives = 1
    last_mine_hit = None
    hint_rect = pygame.Rect(0, 0, 0, 0)
    revive_rect = pygame.Rect(0, 0, 0, 0)

  
    pygame.mixer.music.play(-1)
    pygame.mixer.music.set_volume(0.3)

    clock = pygame.time.Clock()
    running = True

    while running:
       
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                need_reset = False

              
                if event.key == pygame.K_1:
                    current_diff = 0
                    need_reset = True
                elif event.key == pygame.K_2:
                    current_diff = 1
                    need_reset = True
                elif event.key == pygame.K_3:
                    current_diff = 2
                    need_reset = True
                elif event.key == pygame.K_r:
                    need_reset = True

                if need_reset:
                    
                    config = DIFFICULTIES[current_diff]
                    rows = config["rows"]
                    cols = config["cols"]
                    num_mines = config["mines"]
                    win_width = cols * CELL_SIZE
                    win_height = rows * CELL_SIZE + TOP_BAR
                    screen = pygame.display.set_mode((win_width, win_height))
                    board, revealed, flagged = create_empty_board(rows, cols)
                    game_over = False
                    game_won = False
                    first_click = True
                    timer_val = 0
                    timer_started = False
                    hints = 3
                    lives = 1
                    last_mine_hit = None
                    if not pygame.mixer.music.get_busy():
                        pygame.mixer.music.play(-1)

          
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                
                if my <= TOP_BAR and event.button == 1:
                    if hint_rect and hint_rect.collidepoint(mx, my) and hints > 0 and not game_over and not game_won:
                        hints -= 1
                        safe_cells = []
                        for i in range(rows):
                            for j in range(cols):
                                if board[i][j] != -1 and not revealed[i][j] and not flagged[i][j]:
                                    safe_cells.append((i, j))
                        if safe_cells:
                            r, c = random.choice(safe_cells)
                            if first_click:
                                first_click = False
                                place_mines(board, num_mines, r, c, rows, cols)
                                timer_started = True
                                timer_start_ticks = pygame.time.get_ticks()
                            reveal_cell(board, revealed, flagged, r, c, rows, cols)
                            click_sound.play()
                            if check_win(revealed, rows, cols, num_mines):
                                game_won = True
                                pygame.mixer.music.stop()
                    elif revive_rect and revive_rect.collidepoint(mx, my) and game_over and lives > 0:
                        lives -= 1
                        game_over = False
                        for i in range(rows):
                            for j in range(cols):
                                if board[i][j] == -1 and not flagged[i][j]:
                                    revealed[i][j] = False
                        if last_mine_hit:
                            r, c = last_mine_hit
                            revealed[r][c] = False
                            flagged[r][c] = True
                            last_mine_hit = None
                        if not pygame.mixer.music.get_busy():
                            pygame.mixer.music.play(-1)

                elif not game_over and not game_won:
                    
                    if my > TOP_BAR:
                        col = mx // CELL_SIZE
                        row = (my - TOP_BAR) // CELL_SIZE

                        if 0 <= row < rows and 0 <= col < cols:
                            if event.button == 1:
                                
                                if not revealed[row][col] and \
                                   not flagged[row][col]:

                                   
                                    if first_click:
                                        first_click = False
                                        place_mines(board, num_mines,
                                                    row, col, rows, cols)
                                        timer_started = True
                                        timer_start_ticks = \
                                            pygame.time.get_ticks()

                                    if board[row][col] == -1:
                                       
                                        last_mine_hit = (row, col)
                                        revealed[row][col] = True
                                        for i in range(rows):
                                            for j in range(cols):
                                                if board[i][j] == -1:
                                                    revealed[i][j] = True
                                        game_over = True
                                        explosion_sound.play()
                                        pygame.mixer.music.stop()
                                    else:
                                        
                                        reveal_cell(board, revealed, flagged,
                                                    row, col, rows, cols)
                                        click_sound.play()
                                        
                                        if check_win(revealed, rows, cols,
                                                     num_mines):
                                            game_won = True
                                            pygame.mixer.music.stop()

                            elif event.button == 3:
                                
                                if not revealed[row][col]:
                                    flagged[row][col] = \
                                        not flagged[row][col]

       
        if timer_started and not game_over and not game_won:
            timer_val = (pygame.time.get_ticks() - timer_start_ticks) // 1000

     
        screen.fill(BG_COLOR)

        
        flags = count_flags(flagged, rows, cols)
        mines_left = num_mines - flags
        hint_rect, revive_rect = draw_top_bar(screen, mines_left, timer_val, config["name"],
                                              win_width, bar_font, small_font, hints, lives)

       
        draw_board(screen, board, revealed, flagged, rows, cols, cell_font)

        
        if game_over:
            overlay = pygame.Surface((win_width, win_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 130))
            screen.blit(overlay, (0, 0))
            text1 = big_font.render("GAME OVER", True, (255, 80, 80))
            if lives > 0:
                retry_msg = "Click Heart to Revive or R to Restart"
            else:
                retry_msg = "You hit a mine! Press R to restart"
            text2 = msg_font.render(retry_msg, True, WHITE)
            screen.blit(text1, (win_width // 2 - text1.get_width() // 2,
                                win_height // 2 - 30))
            screen.blit(text2, (win_width // 2 - text2.get_width() // 2,
                                win_height // 2 + 20))

        elif game_won:
            overlay = pygame.Surface((win_width, win_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 130))
            screen.blit(overlay, (0, 0))
            text1 = big_font.render("YOU WIN!", True, (80, 255, 80))
            text2 = msg_font.render("Completed in " + str(timer_val) +
                                    " seconds! Press R to restart",
                                    True, WHITE)
            screen.blit(text1, (win_width // 2 - text1.get_width() // 2,
                                win_height // 2 - 30))
            screen.blit(text2, (win_width // 2 - text2.get_width() // 2,
                                win_height // 2 + 20))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    sys.exit()



if __name__ == "__main__":
    main()
