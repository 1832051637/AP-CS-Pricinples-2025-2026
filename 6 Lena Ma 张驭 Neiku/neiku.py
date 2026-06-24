import tkinter as tk
import os
import math

WIDTH, HEIGHT = 400, 300
SPEED = 6

class Game:

    def __init__(self, root):

        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT)
        self.canvas.pack()

        BASE = os.path.dirname(__file__)
        IMG = os.path.join(BASE, "images")
        
        # 自动创建images文件夹
        image_folder = os.path.join(BASE, "images")
        if not os.path.exists(image_folder):
            os.makedirs(image_folder)
            print(f"已创建图片文件夹：{image_folder}")
            print(f"请把你的PNG图片放进去！")
        
        # 列出文件夹里的所有图片
        png_files = [f for f in os.listdir(image_folder) if f.endswith('.png')]
        print(f"找到的图片：{png_files}")
        
        # ===== 输入名字 =====
        self.player_name = ""
        self.naming = True

        # ===== 场景 =====
        self.scene_images = {
            "spawn": tk.PhotoImage(file=os.path.join(IMG, "spawn.png")),
            "right": tk.PhotoImage(file=os.path.join(IMG, "right.png")),
            "left": tk.PhotoImage(file=os.path.join(IMG, "left.png")),
            "upper": tk.PhotoImage(file=os.path.join(IMG, "cave.png")),
        }

        # ===== 动画 =====
        def load_anim(name):
            return [
                tk.PhotoImage(file=os.path.join(IMG, f"{name}_1.png")),
                tk.PhotoImage(file=os.path.join(IMG, f"{name}_2.png")),
                tk.PhotoImage(file=os.path.join(IMG, f"{name}_3.png")),
            ]

        self.animations = {
            "idle": load_anim("player_idle"),
            "up": load_anim("player_up"),
            "down": load_anim("player_down"),
            "left": load_anim("player_left"),
            "right": load_anim("player_right"),
        }

        self.direction = "idle"
        self.anim_frame = 0

        # ===== NPC =====
        self.npc_img = tk.PhotoImage(file=os.path.join(IMG, "npc.png"))
        self.npc_pos = (300, 150)
        self.talked_to_npc = False
        
        # ===== 物品 =====
        self.lighter_img = tk.PhotoImage(file=os.path.join(IMG, "lighter.png"))
        self.lighter_pos = (120, 180)
        self.has_lighter = False
        self.lighter_spawned = False

        # ===== 耐力系统（能量条）=====
        self.energy = 100          # 当前能量
        self.max_energy = 100      # 最大能量
        self.energy_regen = 0.8    # 每帧恢复量（40ms一帧，约每秒20点）
        
        # ===== 任务进度条系统 =====
        self.progress = 0          # 0~100
        # 任务阶段标志
        self.task_talked = False
        self.task_lighter = False
        self.task_boss_defeated = False

        # ===== Boss =====
        self.spirit_img = tk.PhotoImage(file=os.path.join(IMG, "spirit.png"))
        self.bullet_img = tk.PhotoImage(file=os.path.join(IMG, "bullet.png"))

        self.spirit_pos = [200, 120]
        self.spirit_hp = 25
        self.spirit_dir = 1

        self.bullets = []
        self.shoot_cd = 0

        self.in_boss = False
        self.win = False

        # ===== 玩家 =====
        self.player = {"x": 200, "y": 250}

        self.scene = "spawn"
        self.keys = set()

        # ===== 对话系统 =====
        self.dialogue_active = False
        self.dialogue_queue = []
        self.current_text = ""
        self.full_text = ""
        self.text_index = 0
        self.typing = False
        self.speaker = ""

        self.root.bind("<KeyPress>", self.key_down)
        self.root.bind("<KeyRelease>", self.key_up)

        self.loop()

    # ================= 输入 =================
    def key_down(self, e):

        if self.naming:
            if e.keysym == "BackSpace":
                self.player_name = self.player_name[:-1]
            elif e.keysym == "Return":
                if self.player_name.strip() != "":
                    self.naming = False
                    self.show_dialogue([
                        f"(Narration) {self.player_name}... what a nice name.",
                        "(Narration) You slowly wake up.",
                        "(Narration) Something feels wrong.",
                        "(Narration) Your underwear is gone.",
                        "(Narration) ...Go find it."
                    ])
            elif len(e.char) == 1:
                self.player_name += e.char
            return

        self.keys.add(e.keysym.lower())

        if self.dialogue_active:
            if e.keysym.lower() == "space":
                if self.typing:
                    self.finish_typing()
                else:
                    self.next_dialogue()
            return

        if e.keysym.lower() == "o":
            self.interact()

    def key_up(self, e):
        if e.keysym.lower() in self.keys:
            self.keys.remove(e.keysym.lower())

    # ================= 移动 =================
    def move(self):

        if self.dialogue_active or self.naming or self.win:
            return

        moved = False

        if "w" in self.keys:
            self.player["y"] -= SPEED
            self.direction = "up"
            moved = True
        elif "s" in self.keys:
            self.player["y"] += SPEED
            self.direction = "down"
            moved = True
        elif "a" in self.keys:
            self.player["x"] -= SPEED
            self.direction = "left"
            moved = True
        elif "d" in self.keys:
            self.player["x"] += SPEED
            self.direction = "right"
            moved = True

        if not moved:
            self.direction = "idle"

        self.anim_frame += 0.2

    # ================= 场景 =================
    def check_scene(self):
        # ===== 左右切换 =====
        if self.player["x"] > WIDTH:
            if self.scene == "spawn":
                self.scene = "right"
            elif self.scene == "left":
                self.scene = "spawn"
            self.player["x"] = 0

        if self.player["x"] < 0:
            if self.scene == "spawn":
                self.scene = "left"
            elif self.scene == "right":
                self.scene = "spawn"
            self.player["x"] = WIDTH

        # ===== 上方进入Boss（需要打火机）=====
        if self.scene == "spawn" and self.player["y"] < 0:
            if self.has_lighter:
                self.show_dialogue([
                    "(Narration) You light up the cave with your lighter...",
                    "(Narration) Something is waiting for you inside.",
                    "(Narration) Press SPACE to continue."
                ])
                self.scene = "upper_wait"
            else:
                self.show_dialogue([
                    "(Narration) It's too dark in there...",
                    "(Narration) You are afraid of the dark.",
                    "(Narration) You can't get in without a light source.",
                    "(Narration) Maybe someone in the right area can help you."
                ])
                self.player["y"] = 10

        if self.scene == "upper_wait" and not self.dialogue_active:
            self.scene = "upper"
            self.in_boss = True
            self.player["y"] = 250

    # ================= 交互 =================
    def interact(self):
        # 右边地图和NPC对话
        if self.scene == "right" and self.is_near(self.npc_pos):
            if not self.talked_to_npc:
                self.talked_to_npc = True
                self.task_talked = True
                self.update_progress()   # 更新进度条
                self.show_dialogue([
                    "Hey there! Looking for something?",
                    "I saw a strange light in the left area...",
                    "Maybe you can find something useful there.",
                    "Be careful though, it's dangerous!"
                ])
            else:
                self.show_dialogue([
                    "Go check the left area! I'm sure you'll find something."
                ])
        
        # 左边地图捡打火机
        elif self.scene == "left" and not self.has_lighter and self.lighter_spawned and self.is_near(self.lighter_pos):
            self.has_lighter = True
            self.task_lighter = True
            self.update_progress()   # 更新进度条
            self.show_dialogue([
                "(Narration) You picked up a lighter!",
                "(Narration) Now you can enter the dark cave above.",
                "(Narration) Press W to go up when you're ready."
            ])

    # ================= 更新任务进度条 =================
    def update_progress(self):
        # 三个任务各占约33%
        progress = 0
        if self.task_talked:
            progress += 33
        if self.task_lighter:
            progress += 33
        if self.task_boss_defeated:
            progress += 34   # 击败Boss最后34%
        self.progress = min(100, progress)

    # ================= 距离 =================
    def is_near(self, pos):
        return math.hypot(self.player["x"]-pos[0], self.player["y"]-pos[1]) < 40

    # ================= Boss =================
    def update_boss(self):

        if not self.in_boss:
            # 非Boss战时，能量缓慢恢复（移动时也会恢复）
            self.energy = min(self.max_energy, self.energy + self.energy_regen)
            return

        # ===== Boss左右移动 =====
        self.spirit_pos[0] += self.spirit_dir * 2
        if self.spirit_pos[0] < 50 or self.spirit_pos[0] > 350:
            self.spirit_dir *= -1

        # ===== 能量自动恢复（Boss战也恢复）=====
        self.energy = min(self.max_energy, self.energy + self.energy_regen)

        # ===== 子弹冷却和耐力消耗 =====
        self.shoot_cd += 1

        if self.shoot_cd > 10 and self.energy >= 10:   # 有足够能量才能发射
            self.shoot_cd = 0
            self.energy -= 10   # 消耗10点能量

            dx, dy = 0, -6   # 默认向上打

            if self.direction == "up":
                dx, dy = 0, -6
            elif self.direction == "down":
                dx, dy = 0, 6
            elif self.direction == "left":
                dx, dy = -6, 0
            elif self.direction == "right":
                dx, dy = 6, 0

            self.bullets.append([
                self.player["x"],
                self.player["y"],
                dx, dy
            ])

        # ===== 子弹更新 =====
        new_bullets = []
        for b in self.bullets:
            b[0] += b[2]
            b[1] += b[3]

            if math.hypot(b[0]-self.spirit_pos[0], b[1]-self.spirit_pos[1]) < 30:
                self.spirit_hp -= 1
                continue

            if 0 < b[0] < WIDTH and 0 < b[1] < HEIGHT:
                new_bullets.append(b)

        self.bullets = new_bullets

        # ===== 胜利 =====
        if self.spirit_hp <= 0 and not self.win:
            self.win = True
            self.in_boss = False
            self.task_boss_defeated = True
            self.update_progress()   # 进度100%

    # ================= 对话 =================
    def show_dialogue(self, lines):
        self.dialogue_queue = list(lines)
        self.dialogue_active = True
        self.next_dialogue()

    def next_dialogue(self):

        if not self.dialogue_queue:
            self.dialogue_active = False
            return

        line = self.dialogue_queue.pop(0)

        if line.startswith("(Narration)"):
            self.speaker = ""
            self.full_text = line.replace("(Narration)", "")
        elif ":" in line:
            self.speaker, self.full_text = line.split(":", 1)
        else:
            self.speaker = ""
            self.full_text = line

        self.current_text = ""
        self.text_index = 0
        self.typing = True
        self.type_text()

    def type_text(self):
        if self.text_index < len(self.full_text):
            self.current_text += self.full_text[self.text_index]
            self.text_index += 1
            self.root.after(25, self.type_text)
        else:
            self.typing = False

    def finish_typing(self):
        self.current_text = self.full_text
        self.typing = False

    # ================= 绘制 =================
    def draw(self):

        self.canvas.delete("all")

        if self.naming:
            self.canvas.create_text(200, 120, text="Enter your name:")
            self.canvas.create_text(200, 160, text=self.player_name)
            return

        if self.win:
            self.canvas.create_text(200, 150, text="YOU WIN!\nYour underwear has returned!", font=("Arial", 16))
            # 显示最终进度条
            self.draw_progress_bar()
            self.draw_energy_bar()
            return

        bg = "spawn"
        if self.scene in self.scene_images:
            bg = self.scene

        self.canvas.create_image(0, 0, image=self.scene_images[bg], anchor="nw")

        # 在左边地图显示打火机
        if self.scene == "left" and self.talked_to_npc and not self.has_lighter:
            self.lighter_spawned = True
            self.canvas.create_image(self.lighter_pos[0], self.lighter_pos[1], image=self.lighter_img)
        
        # 在右边地图显示NPC
        if self.scene == "right":
            self.canvas.create_image(self.npc_pos[0], self.npc_pos[1], image=self.npc_img)
            self.canvas.create_text(self.npc_pos[0], self.npc_pos[1] - 30, 
                                   text="Press O to talk", fill="white")

        # Boss战
        if self.in_boss:
            self.canvas.create_image(*self.spirit_pos, image=self.spirit_img)
            self.canvas.create_text(200, 20, text=f"HP: {self.spirit_hp}", fill="red")

        # 子弹
        for b in self.bullets:
            self.canvas.create_image(b[0], b[1], image=self.bullet_img)

        # 玩家
        frames = self.animations[self.direction]
        img = frames[int(self.anim_frame) % 3]
        self.canvas.create_image(self.player["x"], self.player["y"], image=img)

        # 对话
        if self.dialogue_active:
            self.canvas.create_rectangle(10, 200, 390, 290, fill="black")
            self.canvas.create_text(20, 225, text=self.current_text, fill="white", anchor="nw", width=360)
        
        # 显示提示
        if self.scene == "spawn" and not self.has_lighter and self.player["y"] < 50:
            self.canvas.create_text(200, 280, text="It's too dark up there...", 
                                   fill="yellow", font=("Arial", 12))
        
        # 绘制能量条和进度条
        self.draw_energy_bar()
        self.draw_progress_bar()

    def draw_energy_bar(self):
        """绘制耐力条（能量条）"""
        # 背景
        self.canvas.create_rectangle(10, 10, 110, 25, fill="gray", outline="white")
        # 当前能量
        energy_width = 100 * (self.energy / self.max_energy)
        self.canvas.create_rectangle(10, 10, 10 + energy_width, 25, fill="cyan", outline="")
        self.canvas.create_text(60, 17, text=f"ENERGY", fill="black", font=("Arial", 8))

    def draw_progress_bar(self):
        """绘制任务进度条"""
        self.canvas.create_rectangle(120, 10, 220, 25, fill="gray", outline="white")
        prog_width = 100 * (self.progress / 100)
        self.canvas.create_rectangle(120, 10, 120 + prog_width, 25, fill="gold", outline="")
        self.canvas.create_text(170, 17, text=f"PROGRESS {int(self.progress)}%", fill="black", font=("Arial", 8))

    # ================= 主循环 =================
    def loop(self):
        self.move()
        self.check_scene()
        self.update_boss()
        self.draw()
        self.root.after(40, self.loop)


root = tk.Tk()
root.title("Game")
Game(root)
root.mainloop()
