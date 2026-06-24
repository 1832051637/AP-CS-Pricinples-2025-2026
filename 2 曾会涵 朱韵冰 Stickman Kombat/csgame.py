import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 480
LEFT_BORDER = 65
RIGHT_BORDER = SCREEN_WIDTH - 65
GAME_TOTAL_TIME = 60
game_timer = GAME_TOTAL_TIME

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Arcade: Lady Nana VS Elaine Hu")
clock = pygame.time.Clock()

running = True
game_over = False
winner = ""

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 0, 200)
YELLOW = (255, 255, 0)
PIXEL_BORDER = (180, 180, 180)
SHIELD_BLUE = (100, 200, 255)

player1 = {
    "name": "Elaine Hu",
    "hp": 100,
    "energy": 0,
    "x": 120,
    "y": 320,
    "speed": 4,
    "state": "idle",
    "attack_cooldown": 0,
    "color": (255, 100, 100),
    "ultimate_timer": 0,
    "vy": 0,
    "on_ground": True,
    "defending": False,
    "defend_hold": False,
    "face_dir": 1
}

player2 = {
    "name": "Lady Nana",
    "hp": 100,
    "energy": 0,
    "x": 640,
    "y": 320,
    "speed": 4,
    "state": "idle",
    "attack_cooldown": 0,
    "color": (100, 100, 255),
    "ultimate_timer": 0,
    "vy": 0,
    "on_ground": True,
    "defending": False,
    "defend_hold": False,
    "face_dir": -1
}

damage_texts = []

P1_START_X = 120
P2_START_X = 640
START_Y = 320

GRAVITY = 0.8
JUMP_POWER = -15
KNOCKBACK = 45


def get_font(size):
    try:
        return pygame.font.SysFont("simhei", size)
    except:
        return pygame.font.SysFont(None, size)

font_small = get_font(24)
font_large = get_font(64)
font_damage = get_font(28)


def draw_arcade_ui():
    pygame.draw.rect(screen, PIXEL_BORDER, (10, 10, SCREEN_WIDTH-20, SCREEN_HEIGHT-20), 2)
    pygame.draw.rect(screen, RED, (50, 30, 180, 20))
    pygame.draw.rect(screen, GREEN, (50, 30, player1["hp"]*1.8, 20))
    pygame.draw.rect(screen, YELLOW, (50, 60, 180, 10))
    pygame.draw.rect(screen, (255, 200, 0), (50, 60, player1["energy"]*1.8, 10))
    name1 = font_small.render(player1["name"], True, WHITE)
    screen.blit(name1, (50 + 90 - name1.get_width()//2, 10))

    pygame.draw.rect(screen, RED, (570, 30, 180, 20))
    pygame.draw.rect(screen, GREEN, (570 + (180 - player2["hp"]*1.8), 30, player2["hp"]*1.8, 20))
    pygame.draw.rect(screen, YELLOW, (570, 60, 180, 10))
    pygame.draw.rect(screen, (255, 200, 0), (570 + (180 - player2["energy"]*1.8), 60, player2["energy"]*1.8, 10))
    name2 = font_small.render(player2["name"], True, WHITE)
    screen.blit(name2, (570 + 90 - name2.get_width()//2, 10))

    time_text = font_small.render(f"TIME: {int(game_timer)}", True, WHITE)
    screen.blit(time_text, (SCREEN_WIDTH // 2 - 45, 15))


def update_defense(player, enemy, hold_defense):
    if hold_defense:
        player["defending"] = True
        player["state"] = "defend"
        player["face_dir"] = 1 if enemy["x"] > player["x"] else -1
        player["defend_hold"] = True
    else:
        player["defending"] = False
        player["defend_hold"] = False


def draw_shield(player):
    if not player["defending"]:
        return
    x = player["x"]
    y = player["y"]
    s = pygame.Surface((120, 200), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (*SHIELD_BLUE, 160), (0, 0, 120, 200))
    pygame.draw.ellipse(s, (*SHIELD_BLUE, 255), (3, 3, 114, 194), 3)
    screen.blit(s, (int(x - 57), int(y - 100)))


def handle_attack(attacker, defender, attack_type):
    if attacker["attack_cooldown"] > 0:
        return
    if attacker["defending"]:
        return

    attack_range = 60 if attack_type != "ultimate" else 80
    if abs(attacker["x"] - defender["x"]) < attack_range:
        # 去掉格挡免伤判定！防御依旧受伤，只减半
        if attack_type == "light":
            damage = 5
            attacker["energy"] = min(100, attacker["energy"] + 15)
        elif attack_type == "heavy":
            damage = 10
            attacker["energy"] = min(100, attacker["energy"] + 25)
        else:
            if attacker["energy"] < 100:
                return
            damage = 30
            attacker["energy"] = 0
            attacker["ultimate_timer"] = 30

        old_hp = defender["hp"]
        # 防御状态伤害减半，必扣血
        if defender["defending"]:
            real_dmg = damage // 2
        else:
            real_dmg = damage
        defender["hp"] = max(0, defender["hp"] - real_dmg)
        real_damage = old_hp - defender["hp"]

        if real_damage > 0:
            damage_texts.append({
                "value": real_damage,
                "x": defender["x"],
                "y": defender["y"] - 80,
                "timer": 30,
                "color": YELLOW if real_damage >= 30 else WHITE
            })

            if defender["x"] < attacker["x"]:
                defender["x"] -= KNOCKBACK
            else:
                defender["x"] += KNOCKBACK
            defender["x"] = max(LEFT_BORDER, min(RIGHT_BORDER, defender["x"]))
            defender["state"] = "hit"
    attacker["state"] = attack_type
    attacker["attack_cooldown"] = 15


def draw_stickman(x, y, color, state, face_dir):
    head_r = 22
    body_l = 55
    limb_l = 35
    cx = x
    cy = y - head_r

    pygame.draw.circle(screen, color, (cx, cy), head_r, 2)
    pygame.draw.line(screen, color, (cx, cy+head_r), (cx, cy+head_r+body_l), 2)
    body_y = cy + head_r + body_l

    if state == "defend":
        mid_x = cx
        mid_y = body_y - 25
        upper_arm_l = 25
        forearm_l = 25
        pygame.draw.line(screen, color, (mid_x, mid_y), (mid_x, mid_y - upper_arm_l), 3)
        pygame.draw.line(screen, color, (mid_x, mid_y - upper_arm_l),
                         (mid_x + face_dir * forearm_l, mid_y - upper_arm_l), 3)
        pygame.draw.line(screen, color, (mid_x, mid_y), (mid_x, mid_y - upper_arm_l), 3)
        pygame.draw.line(screen, color, (mid_x, mid_y - upper_arm_l),
                         (mid_x - face_dir * forearm_l, mid_y - upper_arm_l), 3)
    elif state == "light":
        off_x = face_dir * 45
        pygame.draw.line(screen, color, (cx, body_y-25), (cx + off_x, body_y-20), 3)
        pygame.draw.line(screen, color, (cx, body_y-25), (cx - face_dir*20, body_y-15), 2)
    elif state == "heavy":
        off_x = face_dir * 35
        pygame.draw.line(screen, color, (cx, body_y-20), (cx + off_x, body_y+5), 3)
        pygame.draw.line(screen, color, (cx, body_y-25), (cx - face_dir*20, body_y-15), 2)
    else:
        pygame.draw.line(screen, color, (cx, body_y-25), (cx - face_dir*limb_l, body_y-15), 2)
        pygame.draw.line(screen, color, (cx, body_y-25), (cx + face_dir*limb_l, body_y-15), 2)

    if state == "heavy":
        off_x = face_dir * 45
        pygame.draw.line(screen, color, (cx, body_y), (cx - face_dir*20, body_y+limb_l), 2)
        pygame.draw.line(screen, color, (cx, body_y), (cx + off_x, body_y+20), 3)
    else:
        pygame.draw.line(screen, color, (cx, body_y), (cx-20, body_y+limb_l), 2)
        pygame.draw.line(screen, color, (cx, body_y), (cx+20, body_y+limb_l), 2)


def play_effect(character):
    if character["ultimate_timer"] > 0:
        pulse = 5 + (30 - character["ultimate_timer"]) // 3
        pygame.draw.rect(screen, YELLOW,
                         (character["x"]-pulse-15, character["y"]-60-pulse,
                          30+2*pulse, 100+2*pulse), 2)


def handle_events(player1, player2):
    global game_over, running, winner, game_timer
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_SPACE:
                player1["hp"] = 100
                player2["hp"] = 100
                player1["energy"] = 0
                player2["energy"] = 0
                player1["ultimate_timer"] = 0
                player2["ultimate_timer"] = 0
                player1["defending"] = False
                player2["defending"] = False
                player1["x"] = P1_START_X
                player2["x"] = P2_START_X
                player1["y"] = START_Y
                player2["y"] = START_Y
                player1["vy"] = 0
                player2["vy"] = 0
                player1["on_ground"] = True
                player2["on_ground"] = True
                damage_texts.clear()
                game_timer = GAME_TOTAL_TIME
                game_over = False
                winner = ""


def draw_damage_numbers():
    for dmg in damage_texts[:]:
        dmg["timer"] -= 1
        dmg["y"] -= 1.5
        if dmg["timer"] <= 0:
            damage_texts.remove(dmg)
            continue
        text = font_damage.render(str(dmg["value"]), True, dmg["color"])
        screen.blit(text, (dmg["x"] - text.get_width()//2, int(dmg["y"])))


while running:
    screen.fill(BLACK)
    for y_bg in range(SCREEN_HEIGHT):
        alpha = int(y_bg / SCREEN_HEIGHT * 30)
        pygame.draw.line(screen, (alpha, alpha, alpha), (0, y_bg), (SCREEN_WIDTH, y_bg))

    handle_events(player1, player2)
    if not game_over:
        game_timer -= 1 / 60
        if game_timer <= 0:
            game_over = True
            if player1["hp"] > player2["hp"]:
                winner = player1["name"]
            elif player2["hp"] > player1["hp"]:
                winner = player2["name"]
            else:
                winner = "DRAW"

        for p in [player1, player2]:
            if p["attack_cooldown"] > 0:
                p["attack_cooldown"] -= 1
            if p["ultimate_timer"] > 0:
                p["ultimate_timer"] -= 1

        for p in [player1, player2]:
            p["x"] = max(LEFT_BORDER, min(RIGHT_BORDER, p["x"]))
            p["y"] += p["vy"]
            p["vy"] += GRAVITY
            if p["y"] >= 320:
                p["y"] = 320
                p["vy"] = 0
                p["on_ground"] = True

        keys = pygame.key.get_pressed()
        update_defense(player1, player2, keys[pygame.K_f])
        update_defense(player2, player1, keys[pygame.K_i])

        if not player1["defending"]:
            if keys[pygame.K_a]:
                player1["x"] -= player1["speed"]
            if keys[pygame.K_d]:
                player1["x"] += player1["speed"]
            if keys[pygame.K_w] and player1["on_ground"]:
                player1["vy"] = JUMP_POWER
                player1["on_ground"] = False

        if not player1["defending"] and not game_over:
            if keys[pygame.K_x]:
                handle_attack(player1, player2, "light")
            if keys[pygame.K_c]:
                handle_attack(player1, player2, "heavy")
            if keys[pygame.K_v]:
                handle_attack(player1, player2, "ultimate")

        if not player2["defending"]:
            if keys[pygame.K_LEFT]:
                player2["x"] -= player2["speed"]
            if keys[pygame.K_RIGHT]:
                player2["x"] += player2["speed"]
            if keys[pygame.K_UP] and player2["on_ground"]:
                player2["vy"] = JUMP_POWER
                player2["on_ground"] = False

        if not player2["defending"] and not game_over:
            if keys[pygame.K_j]:
                handle_attack(player2, player1, "light")
            if keys[pygame.K_k]:
                handle_attack(player2, player1, "heavy")
            if keys[pygame.K_l]:
                handle_attack(player2, player1, "ultimate")

        player1["face_dir"] = 1 if player2["x"] > player1["x"] else -1
        player2["face_dir"] = -1 if player1["x"] < player2["x"] else 1

        draw_stickman(player1["x"], player1["y"], player1["color"], player1["state"], player1["face_dir"])
        draw_stickman(player2["x"], player2["y"], player2["color"], player2["state"], player2["face_dir"])
        play_effect(player1)
        play_effect(player2)
        draw_shield(player1)
        draw_shield(player2)
        draw_damage_numbers()

        if player1["attack_cooldown"] <= 10 and not player1["defending"]:
            player1["state"] = "idle"
        if player2["attack_cooldown"] <= 10 and not player2["defending"]:
            player2["state"] = "idle"

        if player1["hp"] <= 0:
            game_over = True
            winner = player2["name"]
        if player2["hp"] <= 0:
            game_over = True
            winner = player1["name"]

    draw_arcade_ui()

    if game_over:
        if winner == "DRAW":
            text = font_large.render("DRAW!", True, WHITE)
        else:
            text = font_large.render(f"{winner} WIN!", True, WHITE)
        screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2 - 30))
        sub_text = font_small.render("Press SPACE to restart", True, WHITE)
        screen.blit(sub_text, (SCREEN_WIDTH//2 - sub_text.get_width()//2, SCREEN_HEIGHT//2 + 30))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()