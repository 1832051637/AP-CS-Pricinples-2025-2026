import pygame
import sys
import random
import time

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BALL_RADIUS = 20
INIT_LIVES = 3
SPAWN_INTERVAL = 1.5
MIN_SPEED = 3
MAX_SPEED = 6
BALL_SPAWN_RANGE = 400

BATTER_WIDTH = 70
BATTER_HEIGHT = 80
BATTER_COLOR = (50, 150, 255)
BATTER_SWING_COLOR = (100, 100, 255)
BATTER_SPEED = 8

BAT_WIDTH = 12
BAT_LENGTH = 60
BAT_COLOR = (80, 40, 0)
BAT_OFFSET_X = 0
BAT_OFFSET_Y = -20
SWING_ANGLE = 45
SWING_DURATION = 8
SWING_RANGE = 60

WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
FONT_SIZE = 30


def load_sounds():
    sounds = {}
    try:
        sounds["hit"] = pygame.mixer.Sound("hit.wav")
        sounds["lose_life"] = pygame.mixer.Sound("lose_life.wav")
        sounds["game_over"] = pygame.mixer.Sound("game_over.wav")
        sounds["hit"].set_volume(0.7)
        sounds["lose_life"].set_volume(0.8)
        sounds["game_over"].set_volume(0.9)
    except:
        sounds["hit"] = None
        sounds["lose_life"] = None
        sounds["game_over"] = None
    return sounds

def spawn_ball(next_id):
    spawn_left = (SCREEN_WIDTH - BALL_SPAWN_RANGE) // 2 + BALL_RADIUS
    spawn_right = (SCREEN_WIDTH + BALL_SPAWN_RANGE) // 2 - BALL_RADIUS
    x = random.randint(spawn_left, spawn_right)
    y = BALL_RADIUS
    speed = random.randint(MIN_SPEED, MAX_SPEED)
    return [next_id, x, y, speed, True, False, []]

def check_hit(batter_center, ball_pos):
    dx = batter_center[0] - ball_pos[0]
    dy = batter_center[1] - ball_pos[1]
    distance = (dx ** 2 + dy ** 2) ** 0.5
    return distance <= SWING_RANGE + BALL_RADIUS

def update_ball(ball, batter_center, swinging, lives):
    ball_id, x, y, speed, active, broken, parts = ball
    hit = False
    lose = False

    if active and not broken:
        y += speed
        ball[2] = y

        if swinging and check_hit(batter_center, (x, y)):
            ball[4] = False
            hit = True

        if y + BALL_RADIUS >= SCREEN_HEIGHT:
            ball[4] = False
            lives -= 1
            lose = True

    return ball, lives, hit, lose

def update_all_balls(ball_list, batter_center, is_swinging, lives):
    new_ball_list = []
    new_lives = lives
    any_hit = False
    any_lose = False

    for ball in ball_list:
        updated_ball, new_lives, hit, lose = update_ball(
            ball, batter_center, is_swinging, new_lives
        )
        new_ball_list.append(updated_ball)
        if hit:
            any_hit = True
        if lose:
            any_lose = True

    return new_ball_list, new_lives, any_hit, any_lose

def create_break_particles(x, y):
    particles = []
    for _ in range(15):
        px = x + random.randint(-BALL_RADIUS, BALL_RADIUS)
        py = y + random.randint(-BALL_RADIUS, BALL_RADIUS)
        vx = random.randint(-5, 5)
        vy = random.randint(-5, 5)
        color = random.choice([RED, WHITE, (255, 100, 100)])
        particles.append([px, py, vx, vy, color, 10])
    return particles

def draw_rotated_bat(screen, color, cx, cy, length, width, angle):
    bat_surface = pygame.Surface((length, width), pygame.SRCALPHA)
    bat_surface.fill(color)
    rotated = pygame.transform.rotate(bat_surface, angle)
    rect = rotated.get_rect(center=(cx, cy))
    screen.blit(rotated, rect.topleft)

def update_particles(particles):
    new_particles = []
    for p in particles:
        px, py, vx, vy, color, life = p
        px += vx
        py += vy
        life -= 1
        if life > 0:
            new_particles.append([px, py, vx, vy, color, life])
    return new_particles


def main():
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Baseball Game")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", FONT_SIZE)
    sounds = load_sounds()

    ball_list = []
    next_ball_id = 1
    last_spawn = time.time()
    lives = INIT_LIVES
    game_running = True
    game_over_sound_played = False
    game_start_time = time.time()
    play_time = 0  # 初始化变量

    batter_x = SCREEN_WIDTH//2 - BATTER_WIDTH//2
    batter_y = SCREEN_HEIGHT - BATTER_HEIGHT - 10
    swinging = False
    swing_timer = 0
    swing_angle = 0

    particles = []

    while True:
        clock.tick(60)
        current_time = time.time()
        if game_running:
            play_time = round(current_time - game_start_time, 1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and game_running:
                swinging = True
                swing_timer = SWING_DURATION
                swing_angle = SWING_ANGLE

        keys = pygame.key.get_pressed()
        if game_running:
            if keys[pygame.K_LEFT] and batter_x > 0:
                batter_x -= BATTER_SPEED
            if keys[pygame.K_RIGHT] and batter_x < SCREEN_WIDTH - BATTER_WIDTH:
                batter_x += BATTER_SPEED

            # 生成新球
            if current_time - last_spawn > SPAWN_INTERVAL:
                ball_list.append(spawn_ball(next_ball_id))
                next_ball_id += 1
                last_spawn = current_time

            batter_center = (batter_x + BATTER_WIDTH//2, batter_y + BATTER_HEIGHT//2)
            ball_list, lives, hit, lose = update_all_balls(ball_list, batter_center, swinging, lives)

            if hit and sounds["hit"]:
                sounds["hit"].play()
                for b in ball_list:
                    if not b[4] and not b[5]:
                        particles.extend(create_break_particles(b[1], b[2]))
                        b[5] = True

            if lose and sounds["lose_life"]:
                sounds["lose_life"].play()

            if lives <= 0:
                game_running = False

            if swing_timer > 0:
                swing_timer -= 1
                swing_angle = SWING_ANGLE * (swing_timer / SWING_DURATION)
            else:
                swinging = False
                swing_angle = 0

            particles = update_particles(particles)

        if not game_running and not game_over_sound_played:
            if sounds["game_over"]:
                sounds["game_over"].play()
            game_over_sound_played = True

        screen.fill(WHITE)
        life_text = font.render(f"Lives: {lives}", True, BLACK)
        time_text = font.render(f"Time: {play_time}s", True, BLACK)
        screen.blit(life_text, (20, 20))
        screen.blit(time_text, (SCREEN_WIDTH - 150, 20))

        for ball in ball_list:
            bid, x, y, s, active, brk, _ = ball
            if active:
                pygame.draw.circle(screen, RED, (x, y), BALL_RADIUS)
                pygame.draw.circle(screen, BLACK, (x, y), BALL_RADIUS, 2)
        for p in particles:
            px, py, _, _, c, _ = p
            pygame.draw.circle(screen, c, (int(px), int(py)), 3)

        batter_rect = pygame.Rect(batter_x, batter_y, BATTER_WIDTH, BATTER_HEIGHT)
        pygame.draw.rect(screen, BATTER_SWING_COLOR if swinging else BATTER_COLOR, batter_rect)

        bat_cx = batter_center[0] + BAT_OFFSET_X
        bat_cy = batter_center[1] + BAT_OFFSET_Y
        draw_rotated_bat(screen, BAT_COLOR, bat_cx, bat_cy, BAT_LENGTH, BAT_WIDTH, swing_angle)

        if not game_running:
            go_font = pygame.font.SysFont("Arial", 60)
            r_font = pygame.font.SysFont("Arial", 40)
            go_text = go_font.render("GAME OVER", True, RED)
            r_text = r_font.render(f"Time: {play_time}s", True, BLACK)
            screen.blit(go_text, (SCREEN_WIDTH//2 - go_text.get_width()//2, 250))
            screen.blit(r_text, (SCREEN_WIDTH//2 - r_text.get_width()//2, 320))

        pygame.display.flip()

if __name__ == "__main__":
    main()