import pygame
import random
import sys

# 初始化
pygame.init()
WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# 专属调色盘
HAMSTER_BROWN = (181, 136, 99)
HAMSTER_PINK = (255, 183, 197)
HAMSTER_DARK = (141, 106, 69)

BLOOD_RED = (255, 50, 50)
DARK_BLOOD = (120, 10, 10)
GOLD = (255, 215, 0)
GRAY = (60, 60, 60)
LIGHT_GRAY = (90, 90, 90)
INPUT_BG = (24, 24, 24)
GREEN = (46, 204, 113)
CYAN = (52, 152, 219)
PURPLE = (155, 89, 182)

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
pygame.display.set_caption("Human vs Ultimate Hamster: Action Edition")

# --- 动态视觉与字体系统 ---
def draw_hamster_v2(screen, x, y, mood):
    """根据仓鼠的心情动态改变形态和色彩"""
    if mood < 30:
        body_color = (130, 120, 110)
        cheek_color = (160, 150, 150)
    elif mood > 80:
        body_color = (230, 140, 70)
        cheek_color = (255, 90, 110)
    else:
        body_color = HAMSTER_BROWN
        cheek_color = HAMSTER_PINK

    # 身体与肚皮
    pygame.draw.ellipse(screen, body_color, (x - 70, y - 50, 140, 100))
    pygame.draw.ellipse(screen, (245, 222, 179), (x - 50, y - 20, 100, 60))
    
    # 耳朵
    pygame.draw.circle(screen, body_color, (x - 55, y - 45), 23)
    pygame.draw.circle(screen, body_color, (x + 55, y - 45), 23)
    pygame.draw.circle(screen, HAMSTER_PINK, (x - 55, y - 45), 13)
    pygame.draw.circle(screen, HAMSTER_PINK, (x + 55, y - 45), 13)
    
    # 眼睛
    pygame.draw.circle(screen, WHITE, (x - 25, y - 15), 12)
    pygame.draw.circle(screen, WHITE, (x + 25, y - 15), 12)
    
    if mood < 30: # 委屈的眼睛
        pygame.draw.circle(screen, BLACK, (x - 25, y - 11), 6)
        pygame.draw.circle(screen, BLACK, (x + 25, y - 11), 6)
        pygame.draw.line(screen, CYAN, (x - 25, y - 5), (x - 25, y + 15), 2)
        pygame.draw.line(screen, CYAN, (x + 25, y - 5), (x + 25, y + 15), 2)
    else: # 灵动的眼睛
        pygame.draw.circle(screen, BLACK, (x - 25, y - 15), 7)
        pygame.draw.circle(screen, BLACK, (x + 25, y - 15), 7)
        pygame.draw.circle(screen, WHITE, (x - 22, y - 18), 2)
        pygame.draw.circle(screen, WHITE, (x + 28, y - 18), 2)
        
    # 鼻子
    pygame.draw.circle(screen, HAMSTER_PINK, (x, y + 5), 7)
    
    # 嘴巴
    if mood < 30:
        pygame.draw.line(screen, BLACK, (x, y + 12), (x - 8, y + 8), 2)
        pygame.draw.line(screen, BLACK, (x, y + 12), (x + 8, y + 8), 2)
    else:
        pygame.draw.line(screen, BLACK, (x, y + 12), (x - 8, y + 18), 2)
        pygame.draw.line(screen, BLACK, (x, y + 12), (x + 8, y + 18), 2)
        
    # 腮红与小爪子
    pygame.draw.circle(screen, cheek_color, (x - 45, y + 10), 12)
    pygame.draw.circle(screen, cheek_color, (x + 45, y + 10), 12)
    pygame.draw.circle(screen, body_color, (x - 35, y + 42), 10)
    pygame.draw.circle(screen, body_color, (x + 35, y + 42), 10)

def get_english_font(font_size, bold=False):
    try:
        return pygame.font.SysFont("Arial", font_size, bold=bold)
    except:
        return pygame.font.Font(None, font_size)

font_death = get_english_font(100, bold=True)
font_death_reason = get_english_font(30, bold=True)
font_win = get_english_font(110, bold=True)
font_big_tip = get_english_font(40, bold=True)
font_medium = get_english_font(28)
font_small = get_english_font(18)
font_input = get_english_font(36)


# --- 独立关卡物体类 ---
class FallingItem:
    def __init__(self, item_type, game_type):
        self.x = random.randint(60, 370)
        self.y = -30
        self.type = item_type
        self.game_type = game_type
        
        if game_type == "train":
            self.speed = random.randint(7, 11)   # 功夫劈砖：极快
        elif game_type == "lock":
            self.speed = random.randint(3, 5)    # 躲避猫爪：慢速体积大
        elif game_type == "snack":
            self.speed = random.randint(5, 8)    # 零食雨：偏快
        else:
            self.speed = random.randint(4, 7)    # 默认速度

    def move(self):
        self.y += self.speed

    def draw(self, screen):
        if self.game_type == "feed":
            if self.type == "good": # 三角奶酪
                pygame.draw.polygon(screen, GOLD, [(self.x, self.y-10), (self.x+12, self.y+10), (self.x-12, self.y+10)])
            else: # 霉变面包
                pygame.draw.rect(screen, (100, 110, 80), (self.x-10, self.y-10, 20, 20))
                
        elif self.game_type == "play":
            if self.type == "good": # 动力流星
                pygame.draw.circle(screen, CYAN, (int(self.x), int(self.y)), 8)
            else: # 乱飞碎石
                pygame.draw.polygon(screen, GRAY, [(self.x-8, self.y), (self.x, self.y-12), (self.x+8, self.y), (self.x, self.y+10)])
                
        elif self.game_type == "clean":
            if self.type == "good": # 绿色废纸屑
                pygame.draw.rect(screen, GREEN, (self.x-8, self.y-6, 16, 12))
            else: # 有毒消毒剂
                pygame.draw.circle(screen, PURPLE, (int(self.x), int(self.y)), 11)
                pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 5)
                
        elif self.game_type == "lock":
            if self.type == "bad": # 巨大的猫爪
                pygame.draw.rect(screen, BLOOD_RED, (self.x-20, self.y-15, 40, 30), border_radius=6)
                pygame.draw.circle(screen, WHITE, (int(self.x-12), int(self.y-15)), 4)
                pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y-18)), 4)
                pygame.draw.circle(screen, WHITE, (int(self.x+12), int(self.y-15)), 4)
            else:
                pygame.draw.circle(screen, GREEN, (int(self.x), int(self.y)), 9)

        elif self.game_type == "train":
            if self.type == "bad": # 沉重的板砖
                pygame.draw.rect(screen, (210, 75, 40), (self.x-18, self.y-10, 36, 20))
            else:
                pygame.draw.rect(screen, GOLD, (self.x-10, self.y-12, 20, 24), 2)

        elif self.game_type == "snack":
            if self.type == "good": # 高级草莓冻干
                pygame.draw.circle(screen, (255, 105, 180), (int(self.x), int(self.y)), 12)
                pygame.draw.circle(screen, GOLD, (int(self.x), int(self.y)), 4)
            else:
                pygame.draw.rect(screen, BLOOD_RED, (self.x-8, self.y-8, 16, 16))

        elif self.game_type == "health":
            if self.type == "bad": # 尖刺流感病毒
                pygame.draw.circle(screen, (139, 0, 0), (int(self.x), int(self.y)), 10)
                pygame.draw.line(screen, BLOOD_RED, (self.x-15, self.y), (self.x+15, self.y), 2)
                pygame.draw.line(screen, BLOOD_RED, (self.x, self.y-15), (self.x, self.y+15), 2)
            else:
                pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 10)


# --- 主游戏引擎 ---
class HamsterGame:
    def __init__(self, name):
        self.hd = {"HP": 50, "LV": 1, "revive": 2, "Name": name, "Mood": 60, "Gold": 25}
        self.round_count = 1
        self.logs = ["Game started! Choose an activity.", "Use A/D or Left/Right to Control!"]
        self.game_over = False
        self.win = False
        self.death_detail = ""
        self.no_upgrade_rounds = 0
        self.last_action = ""

        self.hamster_x = 220
        self.hamster_y = 310
        self.hamster_speed = 9
        
        # 关卡控制状态机
        self.in_action_mode = False
        self.in_tip_view = False      # 新增：是否处于大字规则提示画面
        self.action_timer = 0
        self.falling_items = []
        self.current_game_type = ""
        self.tip_title = ""           # 提示标题
        self.tip_catch = ""           # 应该抓取的东西
        self.tip_dodge = ""           # 应该躲避的东西

    def log(self, text):
        self.logs.append(text)
        if len(self.logs) > 2:
            self.logs.pop(0)

    def change_stat(self, hp_change, mood_change, gold_change=0):
        self.hd["HP"] = max(0, min(100, self.hd["HP"] + hp_change))
        self.hd["Mood"] = max(0, min(100, self.hd["Mood"] + mood_change))
        self.hd["Gold"] = max(0, self.hd["Gold"] + gold_change)

    def setup_tip_screen(self, game_type, title, catch_str, dodge_str, log_msg):
        """进入大字规则缓冲提示界面"""
        self.in_tip_view = True
        self.current_game_type = game_type
        self.tip_title = title
        self.tip_catch = catch_str
        self.tip_dodge = dodge_str
        self.last_action = game_type
        self.log(log_msg)

    def start_action_game(self):
        """玩家在提示界面按下空格后，游戏正式开始"""
        self.in_tip_view = False
        self.in_action_mode = True
        self.action_timer = 240 # 4秒生存时间
        self.falling_items = []

    def update_action_mode(self, keys):
        if not self.in_action_mode:
            return

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.hamster_x = max(75, self.hamster_x - self.hamster_speed)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.hamster_x = min(365, self.hamster_x + self.hamster_speed)

        spawn_rate = 0.06
        if self.current_game_type in ["snack", "health"]:
            spawn_rate = 0.09

        if random.random() < spawn_rate:
            if self.current_game_type in ["feed", "clean"]:
                itype = "good" if random.random() < 0.75 else "bad"
            elif self.current_game_type == "snack":
                itype = "good" if random.random() < 0.9 else "bad"
            elif self.current_game_type in ["lock", "train", "health"]:
                itype = "bad" if random.random() < 0.8 else "good"
            else:
                itype = "bad" if random.random() < 0.5 else "good"
            self.falling_items.append(FallingItem(itype, self.current_game_type))

        hamster_rect = pygame.Rect(self.hamster_x - 60, self.hamster_y - 40, 120, 80)
        
        items_to_keep = []
        for item in self.falling_items:
            item.move()
            box_size = 35 if self.current_game_type in ["lock", "train"] and item.type == "bad" else 20
            item_rect = pygame.Rect(item.x - box_size//2, item.y - box_size//2, box_size, box_size)
            
            if hamster_rect.colliderect(item_rect):
                self.trigger_custom_collision(item.type)
                self.check_game_over()
                if self.game_over: return
            elif item.y > 370:
                if item.type == "good" and self.current_game_type in ["feed", "snack"]:
                    self.change_stat(0, -2)
            else:
                items_to_keep.append(item)
                
        self.falling_items = items_to_keep

        self.action_timer -= 1
        if self.action_timer <= 0:
            self.end_action_mode()

    def trigger_custom_collision(self, item_type):
        name = self.hd["Name"]
        g_type = self.current_game_type

        if g_type == "feed":
            if item_type == "good":
                self.change_stat(5, 5, 2)
                self.log(f"Delicious! {name} ate Cheese Cake! +HP")
            else:
                self.change_stat(-12, -8)
                self.log(f"Yuck! {name} bit Moldy Bread! HP -12")

        elif g_type == "play":
            if item_type == "bad":
                self.change_stat(-10, -15)
                self.log(f"Crashed! Flying rock hit the wheel! Mood -15")
            else:
                self.change_stat(2, 8, 3)
                self.log(f"Awesome! Caught Cosmic Energy Star! +Mood")

        elif g_type == "clean":
            if item_type == "good":
                self.change_stat(1, 4, 4)
                self.log(f"Cleaned! Recycled Paper Scraps! Gold +4")
            else:
                self.change_stat(-15, -10)
                self.log(f"Poisoned! Toxic Detergent splash! HP -15")

        elif g_type == "lock":
            if item_type == "bad":
                self.change_stat(-25, -20)
                self.log(f"CRITICAL! {name} scratched by Big Cat! HP -25!!")
            else:
                self.change_stat(4, 5, 1)
                self.log(f"Safe zone maintained! Bonus gold found.")

        elif g_type == "train":
            if item_type == "bad":
                self.change_stat(-20, -10)
                self.log(f"Ouch! Hard Brick smashed on head! HP -20")
            else:
                self.change_stat(8, 10)
                self.log(f"Epic! {name} absorbs Kung Fu Secrets!")

        elif g_type == "snack":
            if item_type == "good":
                self.change_stat(8, 12, 1)
                self.log(f" Jackpot! Luxury Strawberry Freeze-Dried! +STATS")
            else:
                self.change_stat(-5, -5)

        elif g_type == "health":
            if item_type == "bad":
                self.change_stat(-18, -12)
                self.log(f"Infected! Influenza Germ entered! HP -18")
            else:
                self.change_stat(10, 2)
                self.log(f"Immunity boost! Medical Vitamin injection.")

    def end_action_mode(self):
        self.in_action_mode = False
        self.falling_items = []
        self.check_upgrade()
        self.check_game_over()
        if not self.game_over:
            self.round_count += 1

    # --- 统一规则设定提示栏 ---
    def feed(self):
        self.setup_tip_screen("feed", "1. CAKE COLLECTOR (喂食)", "CATCH: 金色三角奶酪 (+HP)", "AVOID: 灰色霉变面包 (-HP)", "Entering Cake Collector mode...")
    def play(self):
        self.setup_tip_screen("play", "2. WHEEL STORM (玩耍)", "CATCH: 青色流星 (+心情)", "AVOID: 灰色乱飞碎石 (-心情)", "Entering Wheel Storm mode...")
    def clean_cage(self):
        self.setup_tip_screen("clean", "3. DUST SWEEP (打扫)", "CATCH: 绿色废纸屑 (+金币)", "AVOID: 紫色有毒消毒剂 (-HP)", "Entering Dust Sweep mode...")
    def lock_cage(self):
        self.setup_tip_screen("lock", "4. CAT EVADE (锁笼)", "CATCH: 绿色安全光环 (微量奖励)", "AVOID: 红色巨大猫爪 (!!巨额扣血!!)", "Entering Cat Evade mode...")
    def train(self):
        if self.hd["Mood"] < 30:
            self.log(f"{self.hd['Name']} is too depressed to train! Bit your finger.")
            self.change_stat(0, -5)
            return
        self.setup_tip_screen("train", "5. IRON HEAD (功夫训练)", "CATCH: 金色秘籍 (大幅增加属性)", "AVOID: 橙色下落砖头 (-HP)", "Entering Kung Fu mode...")
    def give_snack(self):
        if self.hd["Gold"] < 8:
            self.log("Not enough gold for snacks! (Needs 8 Gold)")
            return
        self.change_stat(0, 5, -8)
        self.setup_tip_screen("snack", "6. SNACK RAIN (加餐)", "CATCH: 粉色草莓冻干 (疯狂加状态)", "AVOID: 红色假零食陷阱 (微量扣除)", "Entering Snack Rain mode...")
    def check_health(self):
        self.setup_tip_screen("health", "7. VIRUS WAR (体检)", "CATCH: 白色免疫抗体 (+HP)", "AVOID: 暗红色流感病毒 (-HP)", "Entering Virus War mode...")

    def buy_snack_item(self, snack_id):
        name = self.hd["Name"]
        if snack_id == 1:
            if self.hd["Gold"] >= 15:
                self.change_stat(20, 20, -15)
                self.log(f"Bought Sunflower Seeds! {name} chewed happily (+20 HP/Mood).")
            else: self.log("Gold insufficient for Sunflower Seeds!")
        elif snack_id == 2:
            if self.hd["Gold"] >= 35:
                self.hd["Gold"] -= 35
                self.change_stat(45, 45, 0)
                self.hd["revive"] += 1
                self.log(f"Bought Dried Strawberry! Revive +1.")
            else: self.log("Gold insufficient for Strawberry!")
        elif snack_id == 3:
            if self.hd["Gold"] >= 60:
                self.hd["Gold"] -= 60
                self.hd["HP"], self.hd["Mood"] = 100, 100
                self.hd["LV"] = min(3, self.hd["LV"] + 1)
                self.log(f"Bought Luxury Cheese Daifuku! {name} Mutated and Leveled Up!")
            else: self.log("Gold insufficient for Cheese Daifuku!")
        
        self.check_upgrade()
        self.check_game_over()

    def check_upgrade(self):
        hp, level, name = self.hd["HP"], self.hd["LV"], self.hd["Name"]
        if level == 1 and hp >= 75 and self.hd["Mood"] >= 60:
            self.hd["LV"] = 2
            self.log(f"PROMOTION! {name} evolved into Lv2 Hamster!")
            self.no_upgrade_rounds = 0
        elif level == 2 and hp >= 90 and self.hd["Mood"] >= 60:
            self.hd["LV"] = 3
            self.log(f"MAX LEVEL! {name} became the Ultimate Sovereign!")
            self.no_upgrade_rounds = 0
        else:
            self.no_upgrade_rounds += 1

    def revive(self):
        name = self.hd["Name"]
        if self.hd["revive"] > 0:
            self.hd["revive"] -= 1
            self.hd["HP"] = 35
            self.hd["Mood"] = 45
            self.log(f"Triggered Revive Charm! Resurrected {name} with 35 HP.")
        else:
            self.game_over = True
            self.win = False
            self.death_detail = f"{name} succumbed to historical crisis of '{self.last_action}'!"

    def check_game_over(self):
        hp, level, name = self.hd["HP"], self.hd["LV"], self.hd["Name"]
        if level == 3 and hp >= 95:
            self.game_over = True
            self.win = True
        elif self.hd["Mood"] <= 0:
            self.game_over = True
            self.win = False
            self.death_detail = f"{name} died of a broken heart (Mood reached 0)!"
        elif self.no_upgrade_rounds >= 25:
            self.game_over = True
            self.win = False
            self.death_detail = f"{name} withered away without mutations for 25 rounds!"
        elif hp <= 0:
            self.revive()


# --- UI 元素组件类 ---
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, font=font_small):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.font = font

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color
        pygame.draw.rect(screen, current_color, self.rect, border_radius=4)
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_click(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


def create_settlement_surface(game):
    surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    if not game.win:
        surf.fill((DARK_BLOOD[0], DARK_BLOOD[1], DARK_BLOOD[2], 235))
        main_txt = font_death.render("WASTED", True, BLOOD_RED)
        surf.blit(main_txt, (WIDTH // 2 - main_txt.get_width() // 2, HEIGHT // 2 - 110))
        detail_txt = font_death_reason.render(game.death_detail, True, WHITE)
        surf.blit(detail_txt, (WIDTH // 2 - detail_txt.get_width() // 2, HEIGHT // 2 + 10))
    else:
        surf.fill((15, 15, 25, 230))
        main_txt = font_win.render("DOMINATED", True, GOLD)
        surf.blit(main_txt, (WIDTH // 2 - main_txt.get_width() // 2, HEIGHT // 2 - 110))
        detail_txt = font_medium.render(f"You successfully tamed {game.hd['Name']} at Day {game.round_count}!", True, WHITE)
        surf.blit(detail_txt, (WIDTH // 2 - detail_txt.get_width() // 2, HEIGHT // 2 + 20))
    return surf


def draw_name_input(screen, input_text):
    screen.fill(BLACK)
    tip_text = font_medium.render("Name your Hamster & Begin the Action Experiment", True, WHITE)
    screen.blit(tip_text, tip_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
    input_rect = pygame.Rect(WIDTH // 2 - 180, HEIGHT // 2, 360, 50)
    pygame.draw.rect(screen, INPUT_BG, input_rect, border_radius=6)
    pygame.draw.rect(screen, WHITE, input_rect, 2, border_radius=6)
    text_surf = font_input.render(input_text, True, GOLD)
    text_rect = text_surf.get_rect(center=input_rect.center)
    screen.blit(text_surf, text_rect)


# --- 主控制流 ---
def main():
    game_phase = "input_name"
    hamster_name = ""
    game = None
    settlement_surf = None
    show_shop = False
    
    restart_btn = Button(WIDTH // 2 - 90, HEIGHT // 2 + 100, 180, 45, "Try Again", GRAY, LIGHT_GRAY, font_medium)

    btn_w, btn_h = 82, 38
    start_x = 32
    gap = 10
    button_titles = ["Feed", "Play", "Clean", "Lock", "Train", "Snack", "Health"]
    action_buttons = [
        Button(start_x + i * (btn_w + gap), HEIGHT - 60, btn_w, btn_h, title, GRAY, LIGHT_GRAY)
        for i, title in enumerate(button_titles)
    ]
    
    shop_toggle_btn = Button(start_x + 7 * (btn_w + gap), HEIGHT - 60, btn_w+5, btn_h, "Snack Bar", (139, 69, 19), (160, 82, 45))

    shop_buttons = [
        Button(440, 100, 320, 42, "1. Sunflower Seeds (15G) [+20 Stats]", (40, 75, 40), (55, 100, 55)),
        Button(440, 155, 320, 42, "2. Dried Strawberry (35G) [+45 / Life+1]", (40, 40, 85), (55, 55, 110)),
        Button(440, 210, 320, 42, "3. Cheese Daifuku (60G) [MAX / Level+1]", (95, 80, 30), (120, 105, 45))
    ]

    clock = pygame.time.Clock()
    FPS = 60

    while True:
        keys = pygame.key.get_pressed()
        if game and game_phase == "game_play" and game.in_action_mode and not game.game_over:
            game.update_action_mode(keys)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if game_phase == "input_name":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and hamster_name.strip() != "":
                        game_phase = "game_play"
                        game = HamsterGame(hamster_name.strip())
                    elif event.key == pygame.K_BACKSPACE:
                        hamster_name = hamster_name[:-1]
                    elif event.key not in [pygame.K_RETURN, pygame.K_ESCAPE] and event.unicode != "":
                        if len(hamster_name) < 12:
                            hamster_name += event.unicode

            elif game_phase == "game_play":
                if game.game_over:
                    if restart_btn.check_click(event):
                        game_phase = "input_name"
                        hamster_name = ""
                        game, settlement_surf, show_shop = None, None, False
                else:
                    # 如果当前在“规则提示界面”，按空格键开始游戏
                    if game.in_tip_view:
                        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                            game.start_action_game()
                        continue # 处于提示区时拦截其他下层按钮点击

                    if not game.in_action_mode:
                        if shop_toggle_btn.check_click(event):
                            show_shop = not show_shop
                            continue
                        
                        if not show_shop:
                            for i, btn in enumerate(action_buttons):
                                if btn.check_click(event):
                                    if i == 0: game.feed()
                                    elif i == 1: game.play()
                                    elif i == 2: game.clean_cage()
                                    elif i == 3: game.lock_cage()
                                    elif i == 4: game.train()
                                    elif i == 5: game.give_snack()
                                    elif i == 6: game.check_health()
                                    break
                        else:
                            for i, s_btn in enumerate(shop_buttons):
                                if s_btn.check_click(event):
                                    game.buy_snack_item(i + 1)
                                    break

        # --- 渲染视图阶段 ---
        screen.fill(BLACK)

        if game_phase == "input_name":
            draw_name_input(screen, hamster_name)
            
        elif game_phase == "game_play" and game is not None:
            if not game.game_over:
                
                # 情况 A：如果处于大字规则提示画面
                if game.in_tip_view:
                    # 在左侧游戏区域绘制一个黑色半透明遮罩
                    pygame.draw.rect(screen, (15, 20, 30), (35, 35, 370, 335))
                    pygame.draw.rect(screen, GOLD, (35, 35, 370, 335), 2)
                    
                    # 渲染大字说明
                    t_surf = font_small.render(game.tip_title, True, GOLD)
                    c_surf = font_small.render(game.tip_catch, True, GREEN)
                    d_surf = font_small.render(game.tip_dodge, True, BLOOD_RED)
                    s_surf = font_medium.render("Press SPACE to Start!", True, WHITE)
                    
                    screen.blit(t_surf, (50, 80))
                    screen.blit(c_surf, (50, 140))
                    screen.blit(d_surf, (50, 190))
                    screen.blit(s_surf, (110, 280))

                # 情况 B：正常的关卡互动或动作游玩画面
                else:
                    pygame.draw.rect(screen, (20, 20, 20), (35, 35, 370, 335))
                    pygame.draw.rect(screen, GRAY, (35, 35, 370, 335), 1)

                    draw_hamster_v2(screen, game.hamster_x, game.hamster_y, game.hd["Mood"])

                    if game.in_action_mode:
                        for item in game.falling_items:
                            item.draw(screen)
                        # 时间进度条
                        pygame.draw.rect(screen, CYAN, (35, 35, int(370 * (game.action_timer/240)), 4))

                # 右侧 HUD 面板面板不受弹窗影响，始终可见
                hp_color = GREEN if game.hd["HP"] > 45 else BLOOD_RED
                screen.blit(font_medium.render(f"HP: {game.hd['HP']}/100", True, hp_color), (435, 40))
                screen.blit(font_medium.render(f"Mood: {game.hd['Mood']}/100", True, GOLD if game.hd["Mood"]>75 else WHITE), (435, 80))
                screen.blit(font_medium.render(f"Gold: ${game.hd['Gold']}", True, GOLD), (435, 120))
                screen.blit(font_medium.render(f"Rank: Level {game.hd['LV']}", True, CYAN), (435, 160))
                screen.blit(font_medium.render(f"Revives: {game.hd['revive']}", True, WHITE), (435, 200))
                screen.blit(font_medium.render(f"Round Days: {game.round_count}", True, WHITE), (435, 240))

                # 下方控制面板
                if not show_shop:
                    pygame.draw.rect(screen, (15, 15, 15), (435, 290, 330, 80), border_radius=4)
                    status_text = "STAGE: RUNNING" if game.in_action_mode else "STAGE: READY (Press Space)" if game.in_tip_view else "STAGE: IDLE"
                    title_surf = font_small.render(status_text, True, GREEN if game.in_action_mode else GOLD if game.in_tip_view else WHITE)
                    screen.blit(title_surf, (450, 320))
                    for btn in action_buttons:
                        btn.draw(screen)
                else:
                    pygame.draw.rect(screen, (35, 25, 20), (435, 85, 330, 185), border_radius=6)
                    for s_btn in shop_buttons:
                        s_btn.draw(screen)

                shop_toggle_btn.draw(screen)

                # 日志终端
                pygame.draw.rect(screen, (10, 10, 10), (35, 385, 730, 115), border_radius=6)
                pygame.draw.rect(screen, GRAY, (35, 385, 730, 115), 1, border_radius=6)
                screen.blit(font_small.render(game.logs[0], True, (140, 140, 140)), (55, 405))
                screen.blit(font_medium.render(game.logs[1], True, WHITE), (55, 445))
                
            else:
                if settlement_surf is None:
                    settlement_surf = create_settlement_surface(game)
                screen.blit(settlement_surf, (0, 0))
                restart_btn.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
