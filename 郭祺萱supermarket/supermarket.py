"""
SuperShop Simulator - AP CSP Supermarket Project
A tile-based supermarket simulator with shopping, inventory, NPCs, and checkout.
"""

import pygame
import sys
import random
import math
import array
from collections import deque

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# =============================================================================
# CONSTANTS & COLORS
# =============================================================================
WIDTH, HEIGHT = 1240, 760
GRID_COLS, GRID_ROWS = 20, 14
CELL_SIZE = 40
MAP_WIDTH = GRID_COLS * CELL_SIZE
MAP_HEIGHT = GRID_ROWS * CELL_SIZE

TOP_BAR_H = 68
LEFT_PANEL_W = 200
RIGHT_PANEL_W = 200
SIDE_MARGIN = 14
# Center map between side panels (no overlap with shopping list / inventory)
MAP_X = LEFT_PANEL_W + SIDE_MARGIN
MAP_Y = TOP_BAR_H + 15
RIGHT_PANEL_X = WIDTH - RIGHT_PANEL_W
MAP_CLIP_RECT = pygame.Rect(MAP_X, MAP_Y, MAP_WIDTH, HEIGHT - MAP_Y)
NAV_Y = MAP_Y + MAP_HEIGHT + 12
NAV_H = HEIGHT - NAV_Y

PLAYER_SPEED = 4
MAX_INVENTORY = 6
SHOPPING_LIST_SIZE = 3
NPC_COUNT = 5
# Collect only when player reaches the selected product's tile (see try_collect)

# Game states
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
STATE_COMPLETE = "COMPLETE"

# Grid tile types
TILE_WALK = 0
TILE_SHELF = 1
TILE_STAFF = 2  # storage / employees only

WHITE = (245, 245, 245)
BLACK = (30, 30, 30)
WALKWAY = (242, 240, 232)
SHELF = (130, 130, 130)
STAFF_ZONE = (90, 95, 110)
PATH_COLOR = (70, 120, 255)
NAV_BG = (210, 214, 220)
HIGHLIGHT = (255, 0, 170)
CHECKOUT_COLOR = (255, 205, 120)
BORDER = (80, 80, 80)
PANEL_BG = (225, 228, 235)
TITLE_BG = (55, 90, 150)
SUCCESS_BG = (40, 120, 70)
UI_ACCENT = (70, 130, 220)

ZONE_COLORS = {
    "SEAFOOD": (120, 190, 255),
    "MEAT": (255, 150, 150),
    "VEGETABLES": (150, 220, 140),
    "DAIRY": (170, 200, 255),
    "SNACKS": (255, 235, 130),
    "FROZEN": (180, 220, 255),
}

# =============================================================================
# DISPLAY SETUP
# =============================================================================
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SuperShop Simulator - AP CSP")
clock = pygame.time.Clock()
title_font = pygame.font.SysFont(None, 36)
font = pygame.font.SysFont(None, 24)
small_font = pygame.font.SysFont(None, 20)

# =============================================================================
# MAP: ZONES & GRID LAYOUT
# =============================================================================
grid = [[TILE_WALK for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]

zones = [
    {"name": "SEAFOOD", "cells": pygame.Rect(1, 1, 7, 5)},
    {"name": "MEAT", "cells": pygame.Rect(12, 1, 6, 4)},
    {"name": "VEGETABLES", "cells": pygame.Rect(10, 6, 6, 4)},
    {"name": "DAIRY", "cells": pygame.Rect(2, 7, 4, 3)},
    {"name": "SNACKS", "cells": pygame.Rect(6, 10, 4, 3)},
    {"name": "FROZEN", "cells": pygame.Rect(14, 9, 5, 3)},
]

staff_zone = pygame.Rect(0, 10, 2, 4)  # employees / storage - never walkable
checkout_zone = pygame.Rect(0, 12, GRID_COLS, 2)
checkout_target_cell = (17, 12)


def mark_blocked(rect, tile_type=TILE_SHELF):
    """Fill a rectangle with blocked tiles (shelves or staff area)."""
    for row in range(rect.y, rect.y + rect.height):
        for col in range(rect.x, rect.x + rect.width):
            if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
                grid[row][col] = tile_type


def carve_walkway_row(row, c1=0, c2=GRID_COLS - 1):
    for col in range(c1, c2 + 1):
        grid[row][col] = TILE_WALK


def carve_walkway_col(col, r1=0, r2=GRID_ROWS - 1):
    for row in range(r1, r2 + 1):
        grid[row][col] = TILE_WALK


def build_layout():
    """Build realistic supermarket floor: departments, aisles, checkout."""
    for zone in zones:
        mark_blocked(zone["cells"])

    mark_blocked(staff_zone, TILE_STAFF)

    # Checkout lanes
    carve_walkway_row(12)
    carve_walkway_row(13)

    # Large central aisles
    carve_walkway_col(8)
    carve_walkway_col(11)
    carve_walkway_row(5)
    carve_walkway_row(9)

    # Smaller department aisles
    carve_walkway_col(1, 0, 11)
    carve_walkway_col(18, 0, 11)
    carve_walkway_row(2, 1, 7)       # seafood
    carve_walkway_row(4, 12, 17)   # meat
    carve_walkway_col(13, 6, 9)    # vegetables
    carve_walkway_col(4, 7, 9)     # dairy
    carve_walkway_col(7, 10, 12)   # snacks (col 7 inner)
    carve_walkway_col(15, 9, 11)   # frozen
    carve_walkway_row(10, 14, 17)  # frozen cross aisle

    grid[0][0] = TILE_WALK


build_layout()


# =============================================================================
# PRODUCTS (name -> cell, image file)
# =============================================================================
products = {
    "Fish": {"cell": (3, 2), "img": "fish.png"},
    "Shrimp": {"cell": (5, 2), "img": "shrimp.png"},
    "Chicken": {"cell": (15, 4), "img": "chicken.png"},
    "Beef": {"cell": (16, 4), "img": "beef.png"},
    "Tomato": {"cell": (13, 7), "img": "tomato.png"},
    "Lettuce": {"cell": (13, 8), "img": "lettuce.png"},
    "Milk": {"cell": (4, 8), "img": "milk.png"},
    "Cheese": {"cell": (4, 7), "img": "cheese.png"},
    "Chips": {"cell": (8, 10), "img": "chips.png"},
    "Chocolate": {"cell": (8, 11), "img": "chocolate.png"},
    "Ice cream": {"cell": (15, 10), "img": "icecream.png"},
    "Pizza": {"cell": (17, 10), "img": "pizza.png"},
}


def load_product_image(filename):
    """Load product icon; draw fallback if image file is missing."""
    try:
        image = pygame.image.load(filename).convert_alpha()
        return pygame.transform.smoothscale(image, (32, 32))
    except Exception:
        fallback = pygame.Surface((32, 32), pygame.SRCALPHA)
        fallback.fill((230, 230, 230))
        pygame.draw.rect(fallback, (120, 120, 120), (0, 0, 32, 32), 2)
        pygame.draw.line(fallback, (120, 120, 120), (0, 0), (31, 31), 2)
        pygame.draw.line(fallback, (120, 120, 120), (31, 0), (0, 31), 2)
        return fallback


product_images = {name: load_product_image(data["img"]) for name, data in products.items()}


# =============================================================================
# SOUND EFFECTS (simple generated beeps - no external files needed)
# =============================================================================
def make_beep(frequency, duration_ms=120, volume=0.35):
    """Create a short beep sound using math (stdlib only)."""
    sample_rate = 22050
    n_samples = int(sample_rate * duration_ms / 1000)
    wave = array.array("h")
    max_sample = int(32767 * volume)
    for i in range(n_samples):
        t = i / sample_rate
        sample = int(max_sample * math.sin(2 * math.pi * frequency * t))
        wave.append(sample)
        wave.append(sample)
    return pygame.mixer.Sound(buffer=wave)


sfx_collect = make_beep(880, 90)
sfx_click = make_beep(520, 60)
sfx_checkout = make_beep(660, 200)


def play_sound(sound):
    try:
        sound.play()
    except Exception:
        pass


# =============================================================================
# PATHFINDING (BFS on walkable tiles)
# =============================================================================
def cell_to_pixel(cell):
    col, row = cell
    x = MAP_X + col * CELL_SIZE + CELL_SIZE // 2
    y = MAP_Y + row * CELL_SIZE + CELL_SIZE // 2
    return x, y


def pixel_to_cell(pos):
    x, y = pos
    col = (x - MAP_X) // CELL_SIZE
    row = (y - MAP_Y) // CELL_SIZE
    return int(col), int(row)


def is_walkable(cell):
    col, row = cell
    if not (0 <= col < GRID_COLS and 0 <= row < GRID_ROWS):
        return False
    return grid[row][col] == TILE_WALK


def bfs_path(start, goal):
    """Return list of cells from start to goal using BFS."""
    if not is_walkable(start) or not is_walkable(goal):
        return []

    queue = deque([start])
    came_from = {start: None}
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    while queue:
        current = queue.popleft()
        if current == goal:
            break
        for dx, dy in directions:
            nxt = (current[0] + dx, current[1] + dy)
            if is_walkable(nxt) and nxt not in came_from:
                came_from[nxt] = current
                queue.append(nxt)

    if goal not in came_from:
        return []

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    path.reverse()
    return path


# =============================================================================
# NPC SHOPPERS
# =============================================================================
NPC_COLORS = [(200, 80, 80), (80, 160, 200), (180, 120, 220), (220, 160, 60), (100, 180, 120)]


class NPCShopper:
    """Simple NPC that wanders on walkways only."""

    def __init__(self, start_cell, color, has_cart=False):
        self.cell = start_cell
        self.pos = list(cell_to_pixel(start_cell))
        self.color = color
        self.has_cart = has_cart
        self.move_cooldown = 0

    def update(self):
        self.move_cooldown -= 1
        if self.move_cooldown > 0:
            return

        options = []
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nxt = (self.cell[0] + dx, self.cell[1] + dy)
            if is_walkable(nxt):
                options.append(nxt)

        if not options:
            return

        self.move_cooldown = random.randint(25, 55)
        self.cell = random.choice(options)
        tx, ty = cell_to_pixel(self.cell)
        self.pos[0] += max(-3, min(3, tx - self.pos[0]))
        self.pos[1] += max(-3, min(3, ty - self.pos[1]))

        if abs(self.pos[0] - tx) <= 3 and abs(self.pos[1] - ty) <= 3:
            self.pos[0], self.pos[1] = tx, ty

    def draw(self, surface):
        x, y = int(self.pos[0]), int(self.pos[1])
        pygame.draw.circle(surface, self.color, (x, y), 8)
        if self.has_cart:
            pygame.draw.rect(surface, (160, 160, 160), (x + 8, y - 4, 10, 8), border_radius=2)


def spawn_npcs():
    """Place NPCs on random walkable tiles (not checkout)."""
    walkable = []
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            if grid[row][col] == TILE_WALK and row < 12:
                walkable.append((col, row))
    random.shuffle(walkable)
    npcs = []
    for i in range(min(NPC_COUNT, len(walkable))):
        cell = walkable[i]
        npcs.append(
            NPCShopper(
                cell,
                NPC_COLORS[i % len(NPC_COLORS)],
                has_cart=random.choice([True, False]),
            )
        )
    return npcs


# =============================================================================
# MAIN GAME CLASS
# =============================================================================
class SupermarketGame:
    """Holds all gameplay state: shopping, inventory, player, UI."""

    def __init__(self):
        self.state = STATE_MENU
        self.reset_play_data()

    def reset_play_data(self):
        """Reset everything for a new shopping run."""
        self.player_cell = (0, 0)
        self.player_pos = list(cell_to_pixel(self.player_cell))
        self.path_cells = []
        self.selected_name = None
        self.target_cell = None

        self.shopping_list = []
        self.collected_from_list = set()
        self.on_map = set(products.keys())
        self.inventory = []

        self.start_ticks = 0
        self.end_ticks = 0
        self.checkout_ready = False
        self.message = ""
        self.npcs = []
        self.nav_buttons = []
        self.menu_buttons = []
        self.complete_buttons = []

    def start_game(self):
        """Begin PLAYING state with a new random shopping list."""
        self.reset_play_data()
        names = list(products.keys())
        self.shopping_list = random.sample(names, SHOPPING_LIST_SIZE)
        self.npcs = spawn_npcs()
        self.state = STATE_PLAYING
        self.start_ticks = pygame.time.get_ticks()
        self.message = "Collect items on your shopping list!"
        play_sound(sfx_click)

    def elapsed_seconds(self):
        if self.start_ticks == 0:
            return 0
        end = self.end_ticks if self.end_ticks else pygame.time.get_ticks()
        return (end - self.start_ticks) // 1000

    def shopping_complete(self):
        return len(self.collected_from_list) >= len(self.shopping_list)

    def set_path_to(self, name, cell):
        """Navigate player to a target cell."""
        self.selected_name = name
        self.target_cell = cell
        path = bfs_path(self.player_cell, cell)
        self.path_cells = path[1:] if len(path) > 1 else []
        # Already standing on a product? Collect only that selected item.
        if not self.path_cells and name in self.on_map and self.player_cell == cell:
            self.try_collect(name)

    def try_collect(self, name):
        """Pick up the selected product when player is on its tile."""
        if name not in self.on_map:
            return False
        if self.selected_name != name:
            return False
        if self.player_cell != products[name]["cell"]:
            return False
        if len(self.inventory) >= MAX_INVENTORY:
            self.message = "Inventory full!"
            return False

        self.on_map.remove(name)
        self.inventory.append(name)
        if name in self.shopping_list:
            self.collected_from_list.add(name)

        play_sound(sfx_collect)
        self.message = f"Collected {name}!"

        if self.shopping_complete() and not self.checkout_ready:
            self.checkout_ready = True
            self.message = "Go to Checkout!"

        return True

    def move_player(self):
        """Smooth tile-to-tile movement along BFS path."""
        if not self.path_cells:
            return

        next_cell = self.path_cells[0]
        target_x, target_y = cell_to_pixel(next_cell)
        dx = target_x - self.player_pos[0]
        dy = target_y - self.player_pos[1]

        if abs(dx) <= PLAYER_SPEED and abs(dy) <= PLAYER_SPEED:
            self.player_pos[0], self.player_pos[1] = target_x, target_y
            self.player_cell = next_cell
            self.path_cells.pop(0)
            self.check_arrival_collections()
        else:
            if dx > 0:
                self.player_pos[0] += PLAYER_SPEED
            elif dx < 0:
                self.player_pos[0] -= PLAYER_SPEED
            if dy > 0:
                self.player_pos[1] += PLAYER_SPEED
            elif dy < 0:
                self.player_pos[1] -= PLAYER_SPEED

    def check_arrival_collections(self):
        """Collect only the product the player navigated to (not nearby others)."""
        if self.path_cells:
            return
        if not self.selected_name or self.selected_name == "Checkout":
            return
        if self.selected_name in self.on_map:
            self.try_collect(self.selected_name)

    def finish_checkout(self):
        """Player reached checkout with all items."""
        self.end_ticks = pygame.time.get_ticks()
        self.state = STATE_COMPLETE
        play_sound(sfx_checkout)

    def handle_map_click(self, mouse_pos):
        """Click a product on the map to walk there."""
        mx, my = mouse_pos
        for name in self.on_map:
            tx, ty = cell_to_pixel(products[name]["cell"])
            if math.hypot(mx - tx, my - ty) <= 22:
                play_sound(sfx_click)
                self.set_path_to(name, products[name]["cell"])
                return True
        return False

    def handle_playing_click(self, mouse_pos):
        for btn in self.nav_buttons:
            if btn["rect"].collidepoint(mouse_pos):
                play_sound(sfx_click)
                if btn["name"] == "Checkout":
                    if self.shopping_complete():
                        self.set_path_to("Checkout", checkout_target_cell)
                    else:
                        left = [i for i in self.shopping_list if i not in self.collected_from_list]
                        self.message = f"Still need: {', '.join(left)}"
                elif btn["name"] in self.on_map:
                    self.set_path_to(btn["name"], btn["target"])
                return

        if self.handle_map_click(mouse_pos):
            return

    def update(self):
        if self.state != STATE_PLAYING:
            return

        self.move_player()

        for npc in self.npcs:
            npc.update()

        # Arrived at checkout?
        if (
            self.checkout_ready
            and self.player_cell == checkout_target_cell
            and not self.path_cells
        ):
            self.finish_checkout()

    # ----- Drawing helpers -----

    def draw_grid(self):
        pygame.draw.rect(
            screen, BORDER, (MAP_X - 2, MAP_Y - 2, MAP_WIDTH + 4, MAP_HEIGHT + 4), 2
        )
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                rect = pygame.Rect(
                    MAP_X + col * CELL_SIZE,
                    MAP_Y + row * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE,
                )
                if checkout_zone.collidepoint(col, row):
                    color = CHECKOUT_COLOR
                elif grid[row][col] == TILE_STAFF:
                    color = STAFF_ZONE
                elif grid[row][col] == TILE_SHELF:
                    color = SHELF
                else:
                    color = WALKWAY
                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, (210, 210, 210), rect, 1)

    def draw_zones(self):
        for zone in zones:
            rect = zone["cells"]
            overlay = pygame.Surface(
                (rect.width * CELL_SIZE, rect.height * CELL_SIZE), pygame.SRCALPHA
            )
            c = ZONE_COLORS[zone["name"]]
            overlay.fill((c[0], c[1], c[2], 90))
            screen.blit(overlay, (MAP_X + rect.x * CELL_SIZE, MAP_Y + rect.y * CELL_SIZE))
            label = small_font.render(zone["name"], True, BLACK)
            screen.blit(label, (MAP_X + rect.x * CELL_SIZE + 6, MAP_Y + rect.y * CELL_SIZE + 6))

        staff_overlay = pygame.Surface(
            (staff_zone.width * CELL_SIZE, staff_zone.height * CELL_SIZE), pygame.SRCALPHA
        )
        staff_overlay.fill((60, 65, 80, 140))
        screen.blit(
            staff_overlay,
            (MAP_X + staff_zone.x * CELL_SIZE, MAP_Y + staff_zone.y * CELL_SIZE),
        )
        staff_label = small_font.render("STORAGE", True, WHITE)
        screen.blit(
            staff_label,
            (MAP_X + staff_zone.x * CELL_SIZE + 4, MAP_Y + staff_zone.y * CELL_SIZE + 20),
        )

        checkout_label = font.render("CHECKOUT", True, BLACK)
        screen.blit(checkout_label, (MAP_X + 10, MAP_Y + checkout_zone.y * CELL_SIZE + 8))

    def draw_products(self):
        for name in self.on_map:
            data = products[name]
            x, y = cell_to_pixel(data["cell"])
            icon_rect = pygame.Rect(0, 0, 34, 34)
            icon_rect.center = (x, y)
            pygame.draw.rect(screen, WHITE, icon_rect)
            pygame.draw.rect(screen, (100, 100, 100), icon_rect, 1)
            screen.blit(product_images[name], (x - 16, y - 16))

            if name in self.shopping_list and name not in self.collected_from_list:
                pygame.draw.rect(screen, (255, 200, 0), icon_rect, 2)

            if self.selected_name == name:
                pygame.draw.rect(screen, HIGHLIGHT, icon_rect, 3)

        if self.selected_name == "Checkout" and self.checkout_ready:
            cx, cy = cell_to_pixel(checkout_target_cell)
            pygame.draw.circle(screen, HIGHLIGHT, (cx, cy), 16, 3)

    def draw_path(self):
        if len(self.path_cells) > 0:
            points = [cell_to_pixel(self.player_cell)] + [
                cell_to_pixel(c) for c in self.path_cells
            ]
            if len(points) > 1:
                pygame.draw.lines(screen, PATH_COLOR, False, points, 4)
                for p in points:
                    pygame.draw.circle(screen, PATH_COLOR, p, 4)

    def draw_player(self):
        pygame.draw.circle(
            screen, (30, 30, 30), (int(self.player_pos[0]), int(self.player_pos[1])), 10
        )
        pygame.draw.circle(
            screen, UI_ACCENT,
            (int(self.player_pos[0]), int(self.player_pos[1])), 10, 2,
        )

    def draw_top_bar(self):
        pygame.draw.rect(screen, TITLE_BG, (0, 0, WIDTH, TOP_BAR_H))
        title = title_font.render("SuperShop Simulator", True, WHITE)
        screen.blit(title, (18, 14))

        if self.state == STATE_PLAYING:
            timer_txt = font.render(f"Time: {self.elapsed_seconds()}s", True, WHITE)
            screen.blit(timer_txt, (WIDTH // 2 - 50, 22))

            status = self.message
            if self.checkout_ready:
                status = "Go to Checkout!"
            status_surf = small_font.render(status[:42], True, (230, 240, 255))
            screen.blit(status_surf, (WIDTH - 340, 26))

            target = self.selected_name if self.selected_name else "None"
            target_surf = small_font.render(f"Target: {target}", True, (200, 220, 255))
            screen.blit(target_surf, (WIDTH - 340, 46))

    def draw_left_panel(self):
        pygame.draw.rect(screen, PANEL_BG, (0, TOP_BAR_H, LEFT_PANEL_W, HEIGHT - TOP_BAR_H))
        pygame.draw.line(screen, BORDER, (LEFT_PANEL_W, TOP_BAR_H), (LEFT_PANEL_W, HEIGHT), 2)

        y = TOP_BAR_H + 16
        header = font.render("Shopping List", True, BLACK)
        screen.blit(header, (14, y))
        y += 32

        if self.state == STATE_MENU:
            hint = small_font.render("Press Start", True, BLACK)
            screen.blit(hint, (14, y))
            return

        for item in self.shopping_list:
            done = item in self.collected_from_list
            color = (60, 140, 60) if done else BLACK
            mark = "[x]" if done else "[ ]"
            text = small_font.render(f"{mark} {item}", True, color)
            screen.blit(text, (14, y))
            if item in product_images and not done:
                screen.blit(product_images[item], (LEFT_PANEL_W - 50, y - 4))
            y += 28

    def draw_right_panel(self):
        rx = RIGHT_PANEL_X
        pygame.draw.rect(screen, PANEL_BG, (rx, TOP_BAR_H, RIGHT_PANEL_W, HEIGHT - TOP_BAR_H))
        pygame.draw.line(screen, BORDER, (rx, TOP_BAR_H), (rx, HEIGHT), 2)

        y = TOP_BAR_H + 16
        header = font.render(f"Inventory ({len(self.inventory)}/{MAX_INVENTORY})", True, BLACK)
        screen.blit(header, (rx + 14, y))
        y += 34

        if not self.inventory:
            screen.blit(small_font.render("(empty)", True, (100, 100, 100)), (rx + 14, y))
            return

        for i, item in enumerate(self.inventory):
            screen.blit(product_images[item], (rx + 14 + (i % 2) * 72, y + (i // 2) * 40))
            label = small_font.render(item[:8], True, BLACK)
            screen.blit(label, (rx + 14 + (i % 2) * 72, y + 34 + (i // 2) * 40))

    def draw_nav_bar(self):
        nav_rect = pygame.Rect(MAP_X, NAV_Y, MAP_WIDTH, NAV_H)
        pygame.draw.rect(screen, NAV_BG, nav_rect)
        pygame.draw.rect(screen, BORDER, nav_rect, 2)
        self.nav_buttons = []

        x = MAP_X + 12
        y = NAV_Y + 18

        for name, data in products.items():
            if name not in self.on_map:
                continue
            rect = pygame.Rect(x, y, 40, 40)
            pygame.draw.rect(screen, WHITE, rect)
            pygame.draw.rect(screen, BORDER, rect, 1)
            screen.blit(product_images[name], (x + 4, y + 4))
            if name in self.shopping_list and name not in self.collected_from_list:
                pygame.draw.rect(screen, (255, 180, 0), rect, 2)
            self.nav_buttons.append({"rect": rect, "name": name, "target": data["cell"]})
            x += 50

        checkout_rect = pygame.Rect(x + 16, y, 130, 40)
        active = self.checkout_ready
        btn_color = CHECKOUT_COLOR if active else (190, 190, 190)
        pygame.draw.rect(screen, btn_color, checkout_rect, border_radius=4)
        pygame.draw.rect(screen, BORDER, checkout_rect, 2, border_radius=4)
        txt = font.render("Checkout", True, BLACK)
        screen.blit(txt, (checkout_rect.x + 22, checkout_rect.y + 10))
        self.nav_buttons.append(
            {"rect": checkout_rect, "name": "Checkout", "target": checkout_target_cell}
        )

    def draw_menu(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((240, 240, 245, 255))
        screen.blit(overlay, (0, 0))

        box = pygame.Rect(WIDTH // 2 - 220, HEIGHT // 2 - 160, 440, 320)
        pygame.draw.rect(screen, WHITE, box, border_radius=12)
        pygame.draw.rect(screen, TITLE_BG, box, 3, border_radius=12)

        screen.blit(title_font.render("SuperShop Simulator", True, TITLE_BG), (box.x + 50, box.y + 30))
        lines = [
            "Collect your shopping list items",
            "Explore the supermarket aisles",
            "Checkout when all items are found",
            "",
            "Click products or use the nav bar",
        ]
        ly = box.y + 85
        for line in lines:
            screen.blit(small_font.render(line, True, BLACK), (box.x + 40, ly))
            ly += 24

        start_rect = pygame.Rect(box.x + 120, box.y + 230, 200, 50)
        pygame.draw.rect(screen, UI_ACCENT, start_rect, border_radius=8)
        pygame.draw.rect(screen, BORDER, start_rect, 2, border_radius=8)
        screen.blit(font.render("Start Shopping", True, WHITE), (start_rect.x + 28, start_rect.y + 14))
        self.menu_buttons = [{"rect": start_rect, "action": "start"}]

    def draw_complete(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((30, 30, 30, 180))
        screen.blit(overlay, (0, 0))

        box = pygame.Rect(WIDTH // 2 - 240, HEIGHT // 2 - 150, 480, 300)
        pygame.draw.rect(screen, SUCCESS_BG, box, border_radius=14)
        pygame.draw.rect(screen, WHITE, box, 3, border_radius=14)

        screen.blit(title_font.render("Shopping Complete!", True, WHITE), (box.x + 70, box.y + 30))
        stats = [
            f"Items collected: {len(self.inventory)}",
            f"Shopping list: {', '.join(self.shopping_list)}",
            f"Time: {self.elapsed_seconds()} seconds",
        ]
        sy = box.y + 95
        for s in stats:
            screen.blit(font.render(s, True, WHITE), (box.x + 40, sy))
            sy += 36

        restart_rect = pygame.Rect(box.x + 130, box.y + 220, 220, 48)
        pygame.draw.rect(screen, WHITE, restart_rect, border_radius=8)
        screen.blit(font.render("Play Again", True, SUCCESS_BG), (restart_rect.x + 52, restart_rect.y + 12))
        self.complete_buttons = [{"rect": restart_rect, "action": "restart"}]

    def draw_playing(self):
        screen.set_clip(MAP_CLIP_RECT)
        self.draw_grid()
        self.draw_zones()
        self.draw_products()
        self.draw_path()
        for npc in self.npcs:
            npc.draw(screen)
        self.draw_player()
        self.draw_nav_bar()
        screen.set_clip(None)

    def draw(self):
        screen.fill((232, 234, 238))
        self.draw_top_bar()

        if self.state in (STATE_PLAYING, STATE_COMPLETE):
            self.draw_playing()

        self.draw_left_panel()
        self.draw_right_panel()

        if self.state == STATE_MENU:
            self.draw_menu()
        elif self.state == STATE_COMPLETE:
            self.draw_complete()


# =============================================================================
# MAIN LOOP
# =============================================================================
def handle_events(game):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse = pygame.mouse.get_pos()

            if game.state == STATE_MENU:
                for btn in game.menu_buttons:
                    if btn["rect"].collidepoint(mouse):
                        game.start_game()
                        return

            elif game.state == STATE_COMPLETE:
                for btn in game.complete_buttons:
                    if btn["rect"].collidepoint(mouse):
                        game.start_game()
                        return

            elif game.state == STATE_PLAYING:
                game.handle_playing_click(mouse)


def main():
    game = SupermarketGame()
    while True:
        handle_events(game)
        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
