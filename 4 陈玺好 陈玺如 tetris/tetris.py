# 俄罗斯方块游戏
# 需要安装 pygame: pip install pygame

try:
    import pygame
except ModuleNotFoundError as e:
    print("缺少依赖：pygame")
    print("请先运行：pip install pygame")
    raise
import json
import os
import random
import sys
import ctypes
from ctypes import wintypes

# 统一控制台编码，避免 Windows 终端中文提示乱码
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Windows API 用来激活窗口
user32 = ctypes.windll.user32
SetForegroundWindow = user32.SetForegroundWindow
GetForegroundWindow = user32.GetForegroundWindow
GetWindowTextW = user32.GetWindowTextW
GetWindowTextLengthW = user32.GetWindowTextW

def bring_window_to_front():
    """强制将 pygame 窗口置前"""
    try:
        hwnd = GetForegroundWindow()
        if hwnd:
            SetForegroundWindow(hwnd)
    except:
        pass


def pick_cjk_font(size):
    """优先选择可显示中文的字体，避免 pygame 默认字体导致中文乱码/方块。"""
    candidates = [
        'Microsoft YaHei', '微软雅黑',
        'SimHei', '黑体',
        'SimSun', '宋体',
        'Noto Sans CJK SC',
        'Source Han Sans SC',
        'WenQuanYi Zen Hei',
        'Arial Unicode MS',
    ]
    for name in candidates:
        if pygame.font.match_font(name):
            return pygame.font.SysFont(name, size)
    return pygame.font.Font(None, size)

# ==================== 常量定义 ====================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
GAME_WIDTH = 300  # 10列 * 30像素
GAME_HEIGHT = 600 # 20行 * 30像素
BLOCK_SIZE = 30
COLS = 10
ROWS = 20

# 颜色定义
COLORS = {
    'bg': (8, 10, 20),
    'game_bg': (18, 20, 36),
    'grid': (44, 48, 74),
    'cyan': (88, 214, 255),
    'magenta': (185, 92, 255),
    'green': (74, 255, 177),
    'orange': (255, 179, 92),
    'white': (255, 255, 255),
    
    # 方块颜色
    'I': (92, 240, 255),
    'O': (255, 219, 102),
    'T': (200, 120, 255),
    'S': (104, 255, 170),
    'Z': (255, 120, 140),
    'J': (120, 166, 255),
    'L': (255, 180, 110)
}

# 方块形状
SHAPES = {
    'I': [[0,0,0,0], [1,1,1,1], [0,0,0,0], [0,0,0,0]],
    'O': [[1,1], [1,1]],
    'T': [[0,1,0], [1,1,1], [0,0,0]],
    'S': [[0,1,1], [1,1,0], [0,0,0]],
    'Z': [[1,1,0], [0,1,1], [0,0,0]],
    'J': [[1,0,0], [1,1,1], [0,0,0]],
    'L': [[0,0,1], [1,1,1], [0,0,0]]
}

SHAPE_KEYS = list(SHAPES.keys())

# 道具定义
POWERUPS = {
    # 注：Pygame 默认字体不一定能渲染 emoji，这里用字母图标保证兼容性
    'HAMMER': {'icon': 'H', 'name': '锤碎', 'desc': '消除3x3区域'},
    'BOMB': {'icon': 'B', 'name': '炸弹', 'desc': '消除整列'},
    'SHIELD': {'icon': 'D', 'name': '护盾', 'desc': '保护底部'},
    'SWAP': {'icon': 'X', 'name': '交换', 'desc': '交换方块'},
    'SLOW': {'icon': 'S', 'name': '缓时', 'desc': '减速5秒'}
}

PIECE_COLOR_KEYS = ['I', 'O', 'T', 'S', 'Z', 'J', 'L']

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def lerp(a, b, t):
    return a + (b - a) * t

def adjust_color(color, factor):
    r, g, b = color
    return (
        int(clamp(r * factor, 0, 255)),
        int(clamp(g * factor, 0, 255)),
        int(clamp(b * factor, 0, 255)),
    )

def clone_piece(piece):
    return {
        'shape': [row[:] for row in piece['shape']],
        'color': piece['color'],
        'x': piece['x'],
        'y': piece['y'],
    }

def shape_size(shape):
    return len(shape[0]), len(shape)

# ==================== 游戏类 ====================
class Tetris:
    def __init__(self):
        pygame.init()
        
        # 禁用按键重复，防止按键触发多次
        pygame.key.set_repeat(0)
        
        pygame.display.set_caption('超级俄罗斯方块')
        
        # 设置图标（使用默认）
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.DOUBLEBUF | pygame.HWSURFACE)
        
        # 确保窗口获得焦点
        pygame.event.get()
        pygame.display.update()
        bring_window_to_front()
        self.clock = pygame.time.Clock()
        self.font = pick_cjk_font(36)
        self.title_font = pick_cjk_font(72)
        self.small_font = pick_cjk_font(24)
        self.tiny_font = pick_cjk_font(20)
        
        # 游戏状态
        self.game_state = 'start'  # start, playing, paused, gameover
        self.game_board = [[None for _ in range(COLS)] for _ in range(ROWS)]

        # 布局
        self.game_x = (SCREEN_WIDTH - GAME_WIDTH) // 2
        top_reserved = 95
        bottom_margin = 20
        self.game_y = min(110, SCREEN_HEIGHT - GAME_HEIGHT - bottom_margin)
        self.game_y = max(top_reserved, self.game_y)
        self.panel_x = self.game_x + GAME_WIDTH + 30
        self.left_panel_x = self.game_x - 150
        self.left_panel_y = self.game_y
        
        # 游戏数据
        self.score = 0
        self.high_score = 0
        self.level = 1
        self.lines = 0
        self.drop_interval = 1000
        self.last_drop_time = 0

        self.high_score_path = os.path.join(os.path.dirname(__file__), 'tetris_highscore.json')
        self.load_high_score()
        
        # 道具
        self.powerups = [None, None, None]
        self.shield_active = False
        self.shield_row = ROWS - 1
        self.slow_active = False
        self.slow_end_time = 0
        self.hold_piece = None
        self.hold_used = False

        self.bag = []
        
        # 连击
        self.combo_count = 0
        self.last_tetris = False
        
        # 方块
        self.current_piece = None
        self.next_piece = None
        
        # 特效
        self.particles = []
        self.flash_alpha = 0
        self.combo_text = None
        self.combo_text_timer = 0

        # 按键防重入
        self._key_held = {
            'left': False, 'right': False, 'down': False,
            'rotate': False, 'rotate_ccw': False, 'hold': False,
            'p1': False, 'p2': False, 'p3': False
        }

        # 初始化
        self.current_piece = self.create_new_piece()
        self.next_piece = self.create_new_piece()
        
    def create_new_piece(self):
        if not self.bag:
            self.bag = SHAPE_KEYS[:]
            random.shuffle(self.bag)
        shape_key = self.bag.pop()
        return {
            'shape': [row[:] for row in SHAPES[shape_key]],
            'color': COLORS[shape_key],
            'x': (COLS - len(SHAPES[shape_key][0])) // 2,
            'y': 0
        }

    def load_high_score(self):
        try:
            if not os.path.exists(self.high_score_path):
                self.high_score = 0
                return
            with open(self.high_score_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.high_score = int(data.get('high_score', 0))
        except Exception:
            self.high_score = 0

    def save_high_score(self):
        try:
            tmp_path = self.high_score_path + '.tmp'
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump({'high_score': int(self.high_score)}, f, ensure_ascii=False)
            os.replace(tmp_path, self.high_score_path)
        except Exception:
            pass

    def commit_high_score_if_needed(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

    def center_piece_spawn(self, piece):
        w, _ = shape_size(piece['shape'])
        piece['x'] = (COLS - w) // 2
        piece['y'] = 0
        return piece

    def spawn_piece(self):
        self.current_piece = self.center_piece_spawn(self.next_piece)
        self.next_piece = self.create_new_piece()
        self.hold_used = False
        if self.check_collision(self.current_piece['shape'], self.current_piece['x'], self.current_piece['y']):
            self.commit_high_score_if_needed()
            self.game_state = 'gameover'
    
    def check_collision(self, shape, x, y):
        for row in range(len(shape)):
            for col in range(len(shape[row])):
                if shape[row][col]:
                    new_x = x + col
                    new_y = y + row
                    
                    if new_x < 0 or new_x >= COLS or new_y >= ROWS:
                        return True
                    
                    if new_y >= 0 and self.game_board[new_y][new_x]:
                        return True
        return False
    
    def rotate_piece(self):
        rotated = list(zip(*reversed(self.current_piece['shape'])))
        rotated = [list(row) for row in rotated]
        
        if not self.check_collision(rotated, self.current_piece['x'], self.current_piece['y']):
            self.current_piece['shape'] = rotated
        elif not self.check_collision(rotated, self.current_piece['x'] - 1, self.current_piece['y']):
            self.current_piece['x'] -= 1
            self.current_piece['shape'] = rotated
        elif not self.check_collision(rotated, self.current_piece['x'] + 1, self.current_piece['y']):
            self.current_piece['x'] += 1
            self.current_piece['shape'] = rotated

    def rotate_piece_ccw(self):
        for _ in range(3):
            self.rotate_piece()
    
    def move_piece(self, dx, dy):
        if not self.check_collision(self.current_piece['shape'], 
                                     self.current_piece['x'] + dx, 
                                     self.current_piece['y'] + dy):
            self.current_piece['x'] += dx
            self.current_piece['y'] += dy
            return True
        return False
    
    def hard_drop(self):
        while self.move_piece(0, 1):
            pass
        self.lock_piece()
    
    def lock_piece(self):
        shape = self.current_piece['shape']
        color = self.current_piece['color']
        
        for row in range(len(shape)):
            for col in range(len(shape[row])):
                if shape[row][col]:
                    y = self.current_piece['y'] + row
                    x = self.current_piece['x'] + col
                    if y >= 0:
                        self.game_board[y][x] = color
        
        self.clear_lines()
        self.spawn_piece()
    
    def clear_lines(self):
        cleared_rows = []
        
        for row in range(ROWS):
            if all(cell is not None for cell in self.game_board[row]):
                cleared_rows.append(row)
        
        if cleared_rows:
            # 处理护盾
            if self.shield_active and ROWS - 1 in cleared_rows:
                cleared_rows.remove(ROWS - 1)
                # 移除护盾保护的一行，将其移到最上面
                for i in range(ROWS - 1, 0, -1):
                    self.game_board[i] = self.game_board[i - 1][:]
                self.game_board[0] = [None] * COLS
                self.shield_active = False
            
            # 消除行
            for row in cleared_rows:
                del self.game_board[row]
                self.game_board.insert(0, [None] * COLS)
                # 创建消除粒子效果
                self.create_clear_particles(row)
            
            # 计分
            count = len(cleared_rows)
            scores = [0, 100, 300, 500, 800]
            base = scores[count] if count < len(scores) else 1000
            
            if count == 4:
                if self.last_tetris:
                    self.combo_count += 1
                    base = base * self.level + self.combo_count * 200
                    self.combo_text = f'Tetris x{self.combo_count + 1}!'
                else:
                    self.last_tetris = True
                    base = base * self.level
                    self.combo_text = 'TETRIS!'
                self.combo_text_timer = 60
            else:
                self.last_tetris = False
                self.combo_count = 0
                base = base * self.level
            
            self.score += base
            
            # 道具掉落
            if random.random() < 0.1 * count:
                self.add_random_powerup()
            
            # 升级
            self.lines += count
            new_level = self.lines // 10 + 1
            if new_level > self.level and new_level <= 15:
                self.level = new_level
                self.drop_interval = max(100, 1000 - (self.level - 1) * 60)
                self.flash_alpha = 100
            
            self.flash_alpha = 80
    
    def create_clear_particles(self, row):
        y = self.game_y + row * BLOCK_SIZE + BLOCK_SIZE // 2
        for _ in range(20):
            self.particles.append({
                'x': self.game_x + random.randint(0, GAME_WIDTH),
                'y': y,
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-5, -1),
                'life': 30,
                'color': COLORS[random.choice(PIECE_COLOR_KEYS)]
            })
    
    def add_random_powerup(self):
        empty = self.powerups.index(None) if None in self.powerups else -1
        if empty >= 0:
            key = random.choice(list(POWERUPS.keys()))
            self.powerups[empty] = key
    
    def use_powerup(self, index):
        if self.game_state != 'playing':
            return
        if self.powerups[index] is None:
            return
        
        powerup = self.powerups[index]
        self.powerups[index] = None
        
        # 特效
        self.flash_alpha = 50

        shape = self.current_piece['shape']
        w, h = shape_size(shape)
        cx = self.current_piece['x'] + (w // 2)
        cy = self.current_piece['y'] + (h // 2)
        
        if powerup == 'HAMMER':
            # 消除3x3区域
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    x, y = cx + dx, cy + dy
                    if 0 <= x < COLS and 0 <= y < ROWS:
                        if self.game_board[y][x]:
                            self.game_board[y][x] = None
                            self.score += 10
            self.score += 200
        
        elif powerup == 'BOMB':
            # 消除整列
            col = clamp(cx, 0, COLS - 1)
            for row in range(ROWS):
                if self.game_board[row][col]:
                    self.game_board[row][col] = None
                    self.score += 10
            self.score += 300
        
        elif powerup == 'SHIELD':
            self.shield_active = True
            self.shield_row = ROWS - 1
        
        elif powerup == 'SWAP':
            # 与下一个交换：当前保持位置，下一个回到预览位置
            old_current = clone_piece(self.current_piece)
            old_next = clone_piece(self.next_piece)
            self.current_piece = old_next
            self.current_piece['x'] = old_current['x']
            self.current_piece['y'] = old_current['y']
            self.next_piece = self.center_piece_spawn(old_current)
            if self.check_collision(self.current_piece['shape'], self.current_piece['x'], self.current_piece['y']):
                # 交换导致碰撞则撤销
                self.current_piece = old_current
                self.next_piece = old_next
        
        elif powerup == 'SLOW':
            self.slow_active = True
            self.slow_end_time = pygame.time.get_ticks() + 5000

    def hold_current(self):
        if self.game_state != 'playing':
            return
        if self.hold_used:
            return

        if self.hold_piece is None:
            self.hold_piece = self.center_piece_spawn(clone_piece(self.current_piece))
            self.spawn_piece()
        else:
            temp = self.center_piece_spawn(clone_piece(self.current_piece))
            self.current_piece = self.center_piece_spawn(clone_piece(self.hold_piece))
            self.hold_piece = temp
            if self.check_collision(self.current_piece['shape'], self.current_piece['x'], self.current_piece['y']):
                # 无法放下则撤销
                self.current_piece, self.hold_piece = self.hold_piece, self.current_piece

        self.hold_used = True
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.game_state in ('start', 'gameover'):
                        self.start_game()
                    elif self.game_state == 'playing':
                        self.hard_drop()

                elif event.key == pygame.K_ESCAPE:
                    if self.game_state == 'playing':
                        self.game_state = 'paused'
                    elif self.game_state == 'paused':
                        self.game_state = 'playing'
                        self.last_drop_time = pygame.time.get_ticks()
                
                elif event.key == pygame.K_p:
                    if self.game_state == 'playing':
                        self.game_state = 'paused'
                    elif self.game_state == 'paused':
                        self.game_state = 'playing'
                        self.last_drop_time = pygame.time.get_ticks()
                
                elif self.game_state == 'playing':
                    pressed_keys = pygame.key.get_pressed()
                    if (event.key == pygame.K_a or event.key == pygame.K_LEFT) and not self._key_held.get('left'):
                        self.move_piece(-1, 0)
                        self._key_held['left'] = True
                    elif (event.key == pygame.K_d or event.key == pygame.K_RIGHT) and not self._key_held.get('right'):
                        self.move_piece(1, 0)
                        self._key_held['right'] = True
                    elif (event.key == pygame.K_s or event.key == pygame.K_DOWN) and not self._key_held.get('down'):
                        if not self.move_piece(0, 1):
                            self.lock_piece()
                        self._key_held['down'] = True
                    elif (event.key == pygame.K_w or event.key == pygame.K_UP or event.key == pygame.K_x) and not self._key_held.get('rotate'):
                        self.rotate_piece()
                        self._key_held['rotate'] = True
                    elif event.key == pygame.K_z and not self._key_held.get('rotate_ccw'):
                        self.rotate_piece_ccw()
                        self._key_held['rotate_ccw'] = True
                    elif (event.key == pygame.K_c or event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT) and not self._key_held.get('hold'):
                        self.hold_current()
                        self._key_held['hold'] = True
                    elif event.key == pygame.K_1 and not self._key_held.get('p1'):
                        self.use_powerup(0)
                        self._key_held['p1'] = True
                    elif event.key == pygame.K_2 and not self._key_held.get('p2'):
                        self.use_powerup(1)
                        self._key_held['p2'] = True
                    elif event.key == pygame.K_3 and not self._key_held.get('p3'):
                        self.use_powerup(2)
                        self._key_held['p3'] = True

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_a, pygame.K_LEFT):
                    self._key_held['left'] = False
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    self._key_held['right'] = False
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    self._key_held['down'] = False
                elif event.key in (pygame.K_w, pygame.K_UP, pygame.K_x):
                    self._key_held['rotate'] = False
                elif event.key == pygame.K_z:
                    self._key_held['rotate_ccw'] = False
                elif event.key in (pygame.K_c, pygame.K_LSHIFT, pygame.K_RSHIFT):
                    self._key_held['hold'] = False
                elif event.key == pygame.K_1:
                    self._key_held['p1'] = False
                elif event.key == pygame.K_2:
                    self._key_held['p2'] = False
                elif event.key == pygame.K_3:
                    self._key_held['p3'] = False
    
    def start_game(self):
        self.game_board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.score = 0
        self.level = 1
        self.lines = 0
        self.drop_interval = 1000
        self.powerups = [None, None, None]
        self.shield_active = False
        self.combo_count = 0
        self.last_tetris = False
        self.particles = []
        self.slow_active = False
        self.slow_end_time = 0
        self.hold_piece = None
        self.hold_used = False
        
        self.current_piece = self.create_new_piece()
        self.next_piece = self.create_new_piece()
        self.current_piece = self.center_piece_spawn(self.current_piece)
        self.next_piece = self.center_piece_spawn(self.next_piece)

        self.game_state = 'playing'
        self.last_drop_time = pygame.time.get_ticks()
        self._key_held = {k: False for k in self._key_held}
    
    def update(self):
        if self.game_state != 'playing':
            return
        
        current_time = pygame.time.get_ticks()

        # 处理缓时道具
        if self.slow_active and current_time > self.slow_end_time:
            self.slow_active = False
        
        interval = self.drop_interval * 2 if self.slow_active else self.drop_interval
        
        if current_time - self.last_drop_time > interval:
            if not self.move_piece(0, 1):
                self.lock_piece()
            self.last_drop_time = current_time
        
        # 更新粒子
        self.particles = [p for p in self.particles if p['life'] > 0]
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.2  # 重力
            p['life'] -= 1
        
        # 更新特效
        if self.flash_alpha > 0:
            self.flash_alpha -= 5
        
        if self.combo_text_timer > 0:
            self.combo_text_timer -= 1
        else:
            self.combo_text = None
    
    def draw(self):
        self.screen.fill(COLORS['bg'])
        
        # 绘制标题
        title = self.title_font.render('TETRIS', True, COLORS['cyan'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        
        # 标题发光效果
        for i in range(3):
            glow = self.title_font.render('TETRIS', True, (*COLORS['cyan'], 50))
            glow_rect = glow.get_rect(center=(title_rect.centerx, title_rect.centery - i))
            self.screen.blit(glow, glow_rect)
        
        self.screen.blit(title, title_rect)
        
        # 游戏区域
        game_x = self.game_x
        game_y = self.game_y
        
        # 游戏区域背景
        pygame.draw.rect(self.screen, COLORS['game_bg'], 
                        (game_x, game_y, GAME_WIDTH, GAME_HEIGHT))
        pygame.draw.rect(self.screen, COLORS['cyan'], 
                        (game_x, game_y, GAME_WIDTH, GAME_HEIGHT), 2)
        
        # 网格线
        for i in range(COLS + 1):
            pygame.draw.line(self.screen, COLORS['grid'],
                           (game_x + i * BLOCK_SIZE, game_y),
                           (game_x + i * BLOCK_SIZE, game_y + GAME_HEIGHT))
        for i in range(ROWS + 1):
            pygame.draw.line(self.screen, COLORS['grid'],
                           (game_x, game_y + i * BLOCK_SIZE),
                           (game_x + GAME_WIDTH, game_y + i * BLOCK_SIZE))
        
        # 绘制已落方块
        for row in range(ROWS):
            for col in range(COLS):
                if self.game_board[row][col]:
                    self.draw_block(game_x + col * BLOCK_SIZE, 
                                   game_y + row * BLOCK_SIZE,
                                   self.game_board[row][col])
        
        # 护盾
        if self.shield_active:
            s = pygame.Surface((GAME_WIDTH, BLOCK_SIZE), pygame.SRCALPHA)
            s.fill((0, 255, 136, 50))
            self.screen.blit(s, (game_x, game_y + (ROWS - 1) * BLOCK_SIZE))
            pygame.draw.rect(self.screen, COLORS['green'],
                           (game_x, game_y + (ROWS - 1) * BLOCK_SIZE, GAME_WIDTH, BLOCK_SIZE), 2)
        
        # 绘制当前方块
        if self.current_piece and self.game_state == 'playing':
            # 幽灵落点
            ghost_y = self.current_piece['y']
            while not self.check_collision(self.current_piece['shape'], self.current_piece['x'], ghost_y + 1):
                ghost_y += 1
            if ghost_y != self.current_piece['y']:
                self.draw_ghost_piece(self.current_piece, ghost_y, game_x, game_y)

            for row in range(len(self.current_piece['shape'])):
                for col in range(len(self.current_piece['shape'][row])):
                    if self.current_piece['shape'][row][col]:
                        self.draw_block(
                            game_x + (self.current_piece['x'] + col) * BLOCK_SIZE,
                            game_y + (self.current_piece['y'] + row) * BLOCK_SIZE,
                            self.current_piece['color']
                        )
        
        # 绘制粒子
        for p in self.particles:
            pygame.draw.circle(self.screen, p['color'], (int(p['x']), int(p['y'])), 3)
        
        # 右侧信息面板
        panel_x = self.panel_x

        # 左侧 Hold
        self.draw_hold_panel()
        
        # 下一个方块
        next_text = self.small_font.render('下一个', True, COLORS['cyan'])
        self.screen.blit(next_text, (panel_x, game_y))
        
        next_bg = pygame.Surface((120, 120))
        next_bg.fill(COLORS['game_bg'])
        pygame.draw.rect(next_bg, (*COLORS['cyan'], 100), (0, 0, 120, 120), 2)
        self.screen.blit(next_bg, (panel_x, game_y + 30))
        
        if self.next_piece:
            self.draw_piece_preview(self.next_piece, panel_x + 10, game_y + 40)
        
        # 信息面板
        info_y = game_y + 180
        info_texts = [
            (f'分数', f'{self.score}'),
            (f'最高分', f'{self.high_score}'),
            (f'等级', f'{self.level}'),
            (f'行数', f'{self.lines}')
        ]
        
        for label, value in info_texts:
            text = self.small_font.render(label, True, (200, 200, 200))
            self.screen.blit(text, (panel_x, info_y))
            
            value_text = self.font.render(value, True, COLORS['green'])
            self.screen.blit(value_text, (panel_x, info_y + 25))
            info_y += 70
        
        # 道具面板
        powerup_y = game_y + 420
        powerup_label = self.small_font.render('道具', True, COLORS['cyan'])
        self.screen.blit(powerup_label, (panel_x, powerup_y))
        
        for i, powerup in enumerate(self.powerups):
            slot_rect = pygame.Rect(panel_x + i * 45, powerup_y + 30, 40, 40)
            
            if powerup:
                pygame.draw.rect(self.screen, (50, 50, 80), slot_rect)
                pygame.draw.rect(self.screen, COLORS['magenta'], slot_rect, 2)
                
                # 绘制道具图标 (使用文字)
                icon = POWERUPS[powerup]['icon']
                icon_text = self.font.render(icon, True, COLORS['white'])
                icon_rect = icon_text.get_rect(center=slot_rect.center)
                self.screen.blit(icon_text, icon_rect)
                
                key_text = self.small_font.render(str(i + 1), True, (150, 150, 150))
                self.screen.blit(key_text, (slot_rect.right - 12, slot_rect.bottom - 12))
            else:
                pygame.draw.rect(self.screen, (30, 30, 50), slot_rect)
                pygame.draw.rect(self.screen, (60, 60, 80), slot_rect, 1)
        
        # 操作说明（右下角信息卡片）
        right_margin = 18
        card_h = 128
        panel_w = SCREEN_WIDTH - panel_x - right_margin
        card_w = int(clamp(panel_w, 200, 280))
        card_x = panel_x
        card_y = game_y + GAME_HEIGHT - card_h

        card = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        card.fill((12, 14, 26, 200))
        pygame.draw.rect(card, (*COLORS['grid'], 170), (0, 0, card_w, card_h), 1)
        self.screen.blit(card, (card_x, card_y))

        header = self.tiny_font.render('操作', True, (210, 210, 225))
        self.screen.blit(header, (card_x + 10, card_y + 8))

        left_lines = [
            'A/D: 移动   ←/→: 移动',
            'S: 软降   Space: 硬降',
            'W/Z/X: 旋转'
        ]
        right_lines = [
            'Shift/C: Hold',
            'ESC/P: 暂停',
            '1-3: 道具'
        ]

        text_color = (176, 182, 205)
        line_h = 20
        base_y = card_y + 30
        col1_x = card_x + 10
        col2_x = card_x + int(card_w * 0.55)

        for i, s in enumerate(left_lines):
            self.screen.blit(self.tiny_font.render(s, True, text_color), (col1_x, base_y + i * line_h))
        for i, s in enumerate(right_lines):
            self.screen.blit(self.tiny_font.render(s, True, text_color), (col2_x, base_y + i * line_h))
        
        # 闪光特效
        if self.flash_alpha > 0:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 255, 255, self.flash_alpha))
            self.screen.blit(flash, (0, 0))
        
        # 连击文字
        if self.combo_text:
            combo_surface = self.font.render(self.combo_text, True, COLORS['orange'])
            combo_rect = combo_surface.get_rect(center=(game_x + GAME_WIDTH // 2, game_y + GAME_HEIGHT // 2))
            self.screen.blit(combo_surface, combo_rect)
        
        # 覆盖层
        if self.game_state == 'start':
            self.draw_overlay('超级俄罗斯方块', '按 空格 键开始')
            hs_text = self.font.render(f'最高分: {self.high_score}', True, COLORS['green'])
            hs_rect = hs_text.get_rect(center=(self.game_x + GAME_WIDTH // 2, self.game_y + GAME_HEIGHT // 2 + 80))
            self.screen.blit(hs_text, hs_rect)
        elif self.game_state == 'paused':
            self.draw_overlay('暂停', '按 ESC / P 键继续')
        elif self.game_state == 'gameover':
            self.draw_gameover()
    
    def draw_block(self, x, y, color):
        inner = pygame.Rect(x + 1, y + 1, BLOCK_SIZE - 2, BLOCK_SIZE - 2)
        pygame.draw.rect(self.screen, color, inner)

        light = adjust_color(color, 1.25)
        dark = adjust_color(color, 0.65)

        # 立体边
        pygame.draw.line(self.screen, light, (inner.left, inner.top), (inner.right - 1, inner.top), 3)
        pygame.draw.line(self.screen, light, (inner.left, inner.top), (inner.left, inner.bottom - 1), 3)
        pygame.draw.line(self.screen, dark, (inner.left, inner.bottom - 1), (inner.right - 1, inner.bottom - 1), 3)
        pygame.draw.line(self.screen, dark, (inner.right - 1, inner.top), (inner.right - 1, inner.bottom - 1), 3)

        # 玻璃高光
        gloss = pygame.Surface((inner.width, inner.height), pygame.SRCALPHA)
        pygame.draw.polygon(gloss, (255, 255, 255, 35), [(0, 0), (inner.width * 0.65, 0), (0, inner.height * 0.65)])
        self.screen.blit(gloss, inner.topleft)
    
    def draw_piece_preview(self, piece, x, y):
        block_size = 20
        offset_x = (120 - len(piece['shape'][0]) * block_size) // 2
        offset_y = (120 - len(piece['shape']) * block_size) // 2
        
        for row in range(len(piece['shape'])):
            for col in range(len(piece['shape'][row])):
                if piece['shape'][row][col]:
                    px = x + offset_x + col * block_size
                    py = y + offset_y + row * block_size
                    pygame.draw.rect(self.screen, piece['color'], 
                                   (px, py, block_size - 1, block_size - 1))

    def draw_ghost_piece(self, piece, ghost_y, game_x, game_y):
        s = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        col = (*piece['color'], 70)
        for row in range(len(piece['shape'])):
            for c in range(len(piece['shape'][row])):
                if piece['shape'][row][c]:
                    x = (piece['x'] + c) * BLOCK_SIZE
                    y = (ghost_y + row) * BLOCK_SIZE
                    pygame.draw.rect(s, col, (x + 2, y + 2, BLOCK_SIZE - 4, BLOCK_SIZE - 4), 2)
        self.screen.blit(s, (game_x, game_y))

    def draw_hold_panel(self):
        x = self.left_panel_x
        y = self.left_panel_y
        label = self.small_font.render('Hold', True, COLORS['cyan'])
        self.screen.blit(label, (x, y))

        bg = pygame.Surface((120, 120))
        bg.fill(COLORS['game_bg'])
        pygame.draw.rect(bg, COLORS['cyan'], (0, 0, 120, 120), 2)
        self.screen.blit(bg, (x, y + 30))

        if self.hold_piece is not None:
            self.draw_piece_preview(self.hold_piece, x + 10, y + 40)
    
    def draw_overlay(self, title, hint):
        overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 10, 26, 200))
        self.screen.blit(overlay, (self.game_x, self.game_y))
        
        title_text = self.title_font.render(title, True, COLORS['magenta'])
        title_rect = title_text.get_rect(center=(self.game_x + GAME_WIDTH // 2, self.game_y + GAME_HEIGHT // 2 - 40))
        self.screen.blit(title_text, title_rect)
        
        hint_text = self.font.render(hint, True, COLORS['cyan'])
        hint_rect = hint_text.get_rect(center=(self.game_x + GAME_WIDTH // 2, self.game_y + GAME_HEIGHT // 2 + 30))
        
        # 闪烁效果
        if pygame.time.get_ticks() % 1000 < 500:
            self.screen.blit(hint_text, hint_rect)
    
    def draw_gameover(self):
        self.commit_high_score_if_needed()
        overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 10, 26, 220))
        self.screen.blit(overlay, (self.game_x, self.game_y))
        
        title_text = self.title_font.render('游戏结束', True, COLORS['magenta'])
        title_rect = title_text.get_rect(center=(self.game_x + GAME_WIDTH // 2, self.game_y + GAME_HEIGHT // 2 - 130))
        self.screen.blit(title_text, title_rect)
        
        stats = [
            (f'最终得分: {self.score}', COLORS['green']),
            (f'最高分: {max(self.high_score, self.score)}', COLORS['cyan']),
            (f'等级: {self.level}', COLORS['cyan']),
            (f'消除行数: {self.lines}', COLORS['orange'])
        ]
        
        for i, (text, color) in enumerate(stats):
            stat_text = self.font.render(text, True, color)
            stat_rect = stat_text.get_rect(center=(self.game_x + GAME_WIDTH // 2, self.game_y + GAME_HEIGHT // 2 - 70 + i * 35))
            self.screen.blit(stat_text, stat_rect)
        
        hint_text = self.font.render('按 空格 键重新开始', True, COLORS['cyan'])
        hint_rect = hint_text.get_rect(center=(self.game_x + GAME_WIDTH // 2, self.game_y + GAME_HEIGHT // 2 + 110))
        if pygame.time.get_ticks() % 1000 < 500:
            self.screen.blit(hint_text, hint_rect)
    
    def run(self):
        while True:
            self.handle_input()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)

# ==================== 主程序 ====================
if __name__ == '__main__':
    try:
        game = Tetris()
        game.run()
    except ImportError:
        print("请先安装 pygame 库:")
        print("pip install pygame")
        sys.exit(1)
