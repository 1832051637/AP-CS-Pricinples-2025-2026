import tkinter as tk
from tkinter import ttk, filedialog
import time
import random
import string

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None

# ─────────────────────────────────────────────
#  NOL World Design Tokens
# ─────────────────────────────────────────────
BG_DARK      = "#0D0F14"
BG_CARD      = "#161A23"
BG_SURFACE   = "#1E2435"
BORDER       = "#2A3050"
ORANGE       = "#FF5C35"
ORANGE_DARK  = "#CC3F1F"
WHITE        = "#F0F2F8"
MUTED        = "#7A85A3"
SUCCESS      = "#2ECC71"
DANGER       = "#E74C3C"
INFO         = "#3A9EE8"

FONT_H2      = ("Segoe UI", 16, "bold")
FONT_H3      = ("Segoe UI", 13, "bold")
FONT_BODY    = ("Segoe UI", 11)
FONT_SMALL   = ("Segoe UI",  9)
FONT_MONO_LG = ("Consolas", 52, "bold")


# ─────────────────────────────────────────────
#  Tiny widget helpers
# ─────────────────────────────────────────────
def L(parent, text, font=FONT_BODY, fg=WHITE, bg=BG_DARK, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)

def F(parent, bg=BG_DARK, **kw):
    return tk.Frame(parent, bg=bg, **kw)

def btn(parent, text, cmd, bg=ORANGE, fg=WHITE, w=20, h=2, font=FONT_H3):
    return tk.Button(parent, text=text, command=cmd,
                     bg=bg, fg=fg, activebackground=ORANGE_DARK,
                     activeforeground=WHITE, font=font, width=w, height=h,
                     relief="flat", cursor="hand2", bd=0, highlightthickness=0)

def back_btn(parent, cmd):
    return tk.Button(parent, text="← Back", command=cmd,
                     bg=BG_CARD, fg=MUTED, activebackground=BG_SURFACE,
                     activeforeground=WHITE, font=FONT_SMALL,
                     relief="flat", cursor="hand2", bd=0, highlightthickness=0)

def entry(parent, var, w=28, large=False, center=False):
    f = ("Consolas", 18, "bold") if large else FONT_BODY
    j = "center" if center else "left"
    return tk.Entry(parent, textvariable=var, font=f, width=w,
                    bg=BG_SURFACE, fg=WHITE, insertbackground=WHITE,
                    relief="flat", bd=8, highlightthickness=1,
                    highlightcolor=ORANGE, highlightbackground=BORDER,
                    justify=j)

def err_label(parent):
    return tk.Label(parent, text="", font=FONT_SMALL, fg=DANGER, bg=BG_DARK)

def divider(parent):
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=20, pady=6)


# ─────────────────────────────────────────────
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("NOL World — Ticket Turbo V8")
        self.root.geometry("620x860")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_DARK)

        # game state
        self.artist_name         = ""
        self.user_name           = ""
        self.password            = ""
        self.selected_date       = ""
        self.ticket_count        = 1
        self.selected_seats      = []
        self.selected_area       = ""
        self.press_go_time       = 0
        self.difficulty_mult     = 1
        self.mode                = "NORMAL"
        self.use_scalper         = False
        self.is_vip              = False
        self.stress_level        = 0
        self.target_ts           = 0
        self.game_active         = False

        self.stock_config = {
            "VIP Rock Zone": {"rows": 10, "cols": 10, "price": 5800},
            "Grandstand A":  {"rows": 15, "cols": 20, "price": 3800},
            "Grandstand B":  {"rows": 20, "cols": 25, "price": 1800},
        }
        self._reset_pool()
        self._global_tick()
        self.show_difficulty()

    # ─── pool / tick ──────────────────────────
    def _reset_pool(self):
        self.pool = {}
        for d in ["June 11", "June 12", "June 13"]:
            self.pool[d] = {
                n: [[0]*c["cols"] for _ in range(c["rows"])]
                for n, c in self.stock_config.items()
            }

    def _global_tick(self):
        if self.game_active:
            self.stress_level = min(30, self.stress_level + 1)
            if self.stress_level > 15:
                self._shake()
        self._restock()
        self._refresh_timer()
        self.root.after(1000, self._global_tick)

    def _restock(self):
        d    = random.choice(list(self.pool))
        area = random.choice(list(self.stock_config))
        r    = random.randint(0, self.stock_config[area]["rows"]-1)
        c    = random.randint(0, self.stock_config[area]["cols"]-1)
        if self.pool[d][area][r][c] == 1:
            self.pool[d][area][r][c] = 0

    def _refresh_timer(self):
        if hasattr(self, "_timer_lbl") and self._timer_lbl.winfo_exists():
            rem = self.target_ts - time.time()
            if (self.is_vip and rem <= 3.0) or rem <= 0.05:
                self._timer_lbl.config(text="GO!", fg=SUCCESS)
                self._buy_btn.config(state="normal", text="BUY NOW",
                                     bg=ORANGE, fg=WHITE)
            else:
                self._timer_lbl.config(text=f"{max(0, round(rem,1))}", fg=ORANGE)
        if hasattr(self, "_stress_lbl") and self._stress_lbl.winfo_exists():
            self._stress_lbl.config(text=f"Stress Level  {self.stress_level}/30")

    def _shake(self):
        x, y  = self.root.winfo_x(), self.root.winfo_y()
        s     = (self.stress_level - 14) * 3
        self.root.geometry(f"+{x+random.randint(-s,s)}+{y+random.randint(-s,s)}")

    def _bot_snatch(self, n):
        for _ in range(int(n)):
            d    = random.choice(list(self.pool))
            area = random.choice(list(self.stock_config))
            r    = random.randint(0, self.stock_config[area]["rows"]-1)
            c    = random.randint(0, self.stock_config[area]["cols"]-1)
            self.pool[d][area][r][c] = 1

    # ─── layout helpers ───────────────────────
    def _clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _header(self, subtitle="", back_cmd=None):
        bar = F(self.root, bg=BG_CARD)
        bar.pack(fill="x")
        row = F(bar, bg=BG_CARD)
        row.pack(fill="x", padx=24, pady=14)
        if back_cmd:
            back_btn(row, back_cmd).pack(side="left", padx=(0,16))
        L(row, "NOL",    font=("Segoe UI",17,"bold"), fg=ORANGE,  bg=BG_CARD).pack(side="left")
        L(row, " World", font=("Segoe UI",17,"bold"), fg=WHITE,   bg=BG_CARD).pack(side="left")
        if subtitle:
            L(bar, subtitle, font=FONT_SMALL, fg=MUTED, bg=BG_CARD).pack(anchor="w", padx=24, pady=(0,10))
        tk.Frame(self.root, bg=ORANGE, height=2).pack(fill="x")

    def _body(self, pad=24):
        f = F(self.root, bg=BG_DARK)
        f.pack(fill="both", expand=True, padx=pad, pady=16)
        return f

    def _section_title(self, parent, text):
        L(parent, text, font=FONT_H2, fg=WHITE, bg=BG_DARK).pack(anchor="w", pady=(0,14))

    def _inline_entry(self, parent, label_text, var, large=False, center=False, width=28):
        L(parent, label_text, font=FONT_SMALL, fg=MUTED, bg=BG_DARK).pack(anchor="w", pady=(10,3))
        e = entry(parent, var, w=width, large=large, center=center)
        e.pack(anchor="w")
        return e

    # ─────────────────────────────────────────
    #  SCREEN 1 — Difficulty
    # ─────────────────────────────────────────
    def show_difficulty(self):
        self._clear()
        self.game_active  = False
        self.stress_level = 0
        self._header("Concert Tickets — Simulator")
        body = self._body()

        self._section_title(body, "Choose Difficulty")
        L(body, "Select how realistic the ticket-buying struggle will be.",
          font=FONT_BODY, fg=MUTED, bg=BG_DARK).pack(anchor="w", pady=(0,20))

        modes = [
            ("REALISTIC",     "Real-world queue stress. Good luck.",      1, 0.30, "NORMAL", ORANGE),
            ("HARDCORE",      "Bot speed ×3. Nearly impossible.",          3, 0.60, "HARD",   DANGER),
            ("ENTERTAINMENT", "Relaxed mode. Easy captcha, less bots.",   1, 0.20, "FUN",    INFO),
        ]
        for label, desc, m, p, mt, accent in modes:
            card = F(body, bg=BG_CARD)
            card.pack(fill="x", pady=6)
            card.config(highlightbackground=BORDER, highlightthickness=1)
            left = F(card, bg=BG_CARD)
            left.pack(side="left", padx=18, pady=16)
            L(left, label, font=FONT_H3, fg=accent, bg=BG_CARD).pack(anchor="w")
            L(left, desc,  font=FONT_SMALL, fg=MUTED, bg=BG_CARD).pack(anchor="w")
            btn(card, "Select →",
                lambda m=m,p=p,mt=mt: self.show_setup(m,p,mt),
                bg=accent, w=12, h=1).pack(side="right", padx=16, pady=16)

    # ─────────────────────────────────────────
    #  SCREEN 2 — Setup (artist + account)
    # ─────────────────────────────────────────
    def show_setup(self, mult, prob, mode_type):
        self.difficulty_mult = mult
        self.mode            = prob
        self._diff_mode      = mode_type   # store for captcha
        self._clear()
        self._header("Event Setup", back_cmd=self.show_difficulty)
        body = self._body()

        self._section_title(body, "Set Up Your Event")

        v_artist   = tk.StringVar()
        v_user     = tk.StringVar()
        v_pw       = tk.StringVar()
        v_vip      = tk.StringVar()
        v_scalper  = tk.BooleanVar(value=False)

        self._inline_entry(body, "Artist / Tour name", v_artist)
        self._inline_entry(body, "Username", v_user)
        e_pw = self._inline_entry(body, "Password", v_pw)
        e_pw.config(show="●")

        # scalper toggle
        L(body, "Options", font=FONT_SMALL, fg=MUTED, bg=BG_DARK).pack(anchor="w", pady=(14,4))
        scalper_row = F(body, bg=BG_SURFACE)
        scalper_row.pack(fill="x", pady=2)
        scalper_row.config(highlightbackground=BORDER, highlightthickness=1)
        L(scalper_row, "Hire Scalper Bot  (50% ban risk)", font=FONT_BODY,
          fg=WHITE, bg=BG_SURFACE).pack(side="left", padx=16, pady=10)
        chk = tk.Checkbutton(scalper_row, variable=v_scalper,
                             bg=BG_SURFACE, fg=ORANGE,
                             activebackground=BG_SURFACE,
                             selectcolor=BG_DARK,
                             relief="flat", bd=0)
        chk.pack(side="right", padx=16)

        self._inline_entry(body, "VIP Member Code  (leave blank if none)", v_vip, width=20)

        err = err_label(body)
        err.pack(anchor="w", pady=(6,0))

        def go():
            artist = v_artist.get().strip() or "Mystery Artist"
            user   = v_user.get().strip()   or "Guest"
            if not user:
                err.config(text="Please enter a username.")
                return
            self.artist_name  = artist
            self.user_name    = user
            self.password     = v_pw.get() or "123456"
            self.use_scalper  = v_scalper.get()
            self.is_vip       = (v_vip.get().strip() == "0613")
            self.mode         = self._diff_mode
            self.target_ts    = time.time() + 8
            self.show_countdown()

        btn(body, "Continue →", go, w=22, h=2).pack(anchor="w", pady=18)

    # ─────────────────────────────────────────
    #  SCREEN 3 — Countdown
    # ─────────────────────────────────────────
    def show_countdown(self):
        self._clear()
        self._header(f"On-sale countdown — {self.artist_name}",
                     back_cmd=self.show_difficulty)
        body = self._body()

        # event card
        card = F(body, bg=BG_CARD)
        card.pack(fill="x", pady=(0,20))
        card.config(highlightbackground=BORDER, highlightthickness=1)
        L(card, self.artist_name, font=FONT_H2, fg=WHITE, bg=BG_CARD).pack(anchor="w", padx=20, pady=(14,6))

        tags = F(card, bg=BG_CARD)
        tags.pack(padx=20, pady=(0,14), anchor="w")
        vip_text    = "VIP Member ✓" if self.is_vip else "Standard"
        scalper_txt = "Scalper Active ⚠" if self.use_scalper else "No Scalper"
        for t, c in [(self.mode, ORANGE), (vip_text, INFO),
                     (scalper_txt, DANGER if self.use_scalper else MUTED)]:
            tk.Label(tags, text=t, font=FONT_SMALL, bg=BG_SURFACE, fg=c,
                     padx=10, pady=3).pack(side="left", padx=4)

        L(body, "Sale Opens In", font=FONT_BODY, fg=MUTED, bg=BG_DARK).pack(pady=(10,0))
        self._timer_lbl = tk.Label(body, text="--.-", font=FONT_MONO_LG, fg=ORANGE, bg=BG_DARK)
        self._timer_lbl.pack()

        self._stress_lbl = L(body, "Stress Level  0/30", font=FONT_SMALL, fg=MUTED, bg=BG_DARK)
        self._stress_lbl.pack(pady=4)

        self._buy_btn = btn(body, "Waiting for sale…", self._enter_queue,
                            bg=BG_SURFACE, fg=MUTED, w=24, h=2)
        self._buy_btn.config(state="disabled")
        self._buy_btn.pack(pady=20)

    # ─────────────────────────────────────────
    #  SCREEN 4 — Queue
    # ─────────────────────────────────────────
    def _enter_queue(self):
        self.game_active = True
        if self.use_scalper and random.random() < 0.50:
            self.show_banned()
            return
        if self.press_go_time == 0:
            self.press_go_time = time.time()
        self.show_queue()

    def show_queue(self):
        self._clear()
        self._header("Virtual Queue", back_cmd=self._leave_queue)
        body = self._body()

        self._section_title(body, "You're in the Queue")
        L(body, "Hang tight — you'll be let in shortly.",
          font=FONT_BODY, fg=MUTED, bg=BG_DARK).pack(pady=(0,20))

        self._q_lbl = tk.Label(body, text="Calculating…",
                               font=("Segoe UI",18,"bold"), fg=ORANGE, bg=BG_DARK)
        self._q_lbl.pack(pady=(0,16))

        s = ttk.Style()
        s.theme_use("clam")
        s.configure("NOL.Horizontal.TProgressbar",
                    troughcolor=BG_SURFACE, background=ORANGE, thickness=8)
        self._q_bar = ttk.Progressbar(body, style="NOL.Horizontal.TProgressbar",
                                      mode="determinate", length=500, maximum=100)
        self._q_bar.pack()

        self._q_count = random.randint(10000, 20000)
        self._q_max   = self._q_count
        if self.use_scalper: self._q_count //= 15
        if self.is_vip:      self._q_count //= 5
        self._run_queue()

    def _leave_queue(self):
        self.game_active   = False
        self.press_go_time = 0
        self.show_countdown()

    def _run_queue(self):
        if not (hasattr(self, "_q_lbl") and self._q_lbl.winfo_exists()):
            return
        self._bot_snatch(random.randint(10,20) * self.difficulty_mult * 14)
        if self._q_count <= 0:
            self.show_captcha()
        else:
            speed = (random.randint(1500,2500) if self.use_scalper
                     else random.randint(400,750))
            self._q_count -= speed
            n   = max(0, self._q_count)
            pct = 100 - int(n / max(self._q_max,1) * 100)
            self._q_lbl.config(text=f"{n:,}  people ahead")
            self._q_bar["value"] = pct
            self.root.after(300, self._run_queue)

    # ─────────────────────────────────────────
    #  SCREEN 4b — Banned
    # ─────────────────────────────────────────
    def show_banned(self):
        self._clear()
        self._header("Account Banned")
        body = self._body()

        card = F(body, bg="#2B0A0A")
        card.pack(fill="x", pady=(20,0))
        card.config(highlightbackground=DANGER, highlightthickness=1)
        L(card, "⚠  Scalper Detected", font=FONT_H2, fg=DANGER, bg="#2B0A0A").pack(padx=20, pady=12)
        L(card, "Your account has been flagged and suspended.",
          font=FONT_BODY, fg=WHITE, bg="#2B0A0A").pack(padx=20, pady=(0,14))

        btn(body, "Register Again →", self.show_setup_restart, w=24, h=2).pack(pady=20)
        btn(body, "← Back to Menu", self.show_difficulty,
            bg=BG_SURFACE, fg=MUTED, w=24, h=1).pack()

    def show_setup_restart(self):
        # re-open setup keeping current difficulty
        self.show_setup(self.difficulty_mult,
                        {"NORMAL":0.30,"HARD":0.60,"FUN":0.20}.get(self.mode,0.30),
                        self.mode)

    # ─────────────────────────────────────────
    #  SCREEN 5 — CAPTCHA
    # ─────────────────────────────────────────
    def show_captcha(self):
        self._clear()
        self._header("Security Check", back_cmd=self._leave_queue)
        body = self._body()

        if self.mode == "FUN":
            a, b      = random.randint(10,99), random.randint(10,99)
            self._cap = str(a+b)
            prompt    = f"Quick math:  {a}  +  {b}  = ?"
        else:
            self._cap = "".join(random.choices(string.ascii_uppercase+string.digits, k=5))
            prompt    = f"Enter the CAPTCHA below:"

        self._section_title(body, "Verify You're Human")

        # captcha display
        cap_box = F(body, bg=BG_SURFACE)
        cap_box.pack(fill="x", pady=(0,20))
        cap_box.config(highlightbackground=BORDER, highlightthickness=1)
        L(cap_box, prompt, font=FONT_BODY, fg=MUTED, bg=BG_SURFACE).pack(padx=20, pady=(14,4))
        L(cap_box, self._cap, font=("Consolas",28,"bold"), fg=ORANGE, bg=BG_SURFACE).pack(pady=(0,14))

        v_cap = tk.StringVar()
        self._inline_entry(body, "Your answer:", v_cap, width=20)
        cap_entry = body.winfo_children()[-1]
        cap_entry.focus_set()

        err = err_label(body)
        err.pack(anchor="w", pady=(6,0))

        def check(e=None):
            if v_cap.get().strip() == self._cap:
                self.show_pick_date()
            else:
                err.config(text="Wrong answer — back to queue!")
                self.root.after(1200, self.show_queue)

        cap_entry.bind("<Return>", check)
        btn(body, "Confirm →", check, w=22, h=2).pack(anchor="w", pady=14)

    # ─────────────────────────────────────────
    #  SCREEN 6 — Pick Date
    # ─────────────────────────────────────────
    def show_pick_date(self):
        self._clear()
        self._header("Select Date", back_cmd=self.show_queue)
        body = self._body()
        self._section_title(body, "Choose a Date")

        for d in ["June 11", "June 12", "June 13"]:
            card = F(body, bg=BG_CARD)
            card.pack(fill="x", pady=6)
            card.config(highlightbackground=BORDER, highlightthickness=1)
            L(card, d, font=FONT_H3, fg=WHITE, bg=BG_CARD).pack(side="left", padx=18, pady=18)
            btn(card, "Select →",
                lambda date=d: self._choose_date(date),
                w=12, h=1).pack(side="right", padx=16, pady=14)

    def _choose_date(self, d):
        self.selected_date = d
        self.show_pick_quantity()

    # ─────────────────────────────────────────
    #  SCREEN 7 — Pick Quantity
    # ─────────────────────────────────────────
    def show_pick_quantity(self):
        self._clear()
        self._header(f"Tickets — {self.selected_date}", back_cmd=self.show_pick_date)
        body = self._body()
        self._section_title(body, "Number of Tickets")
        L(body, "How many tickets would you like?",
          font=FONT_BODY, fg=MUTED, bg=BG_DARK).pack(anchor="w", pady=(0,24))

        row = F(body, bg=BG_DARK)
        row.pack(anchor="w")
        for i in [1, 2, 4]:
            btn(row, str(i),
                lambda q=i: self._choose_qty(q),
                w=7, h=4).pack(side="left", padx=8)

    def _choose_qty(self, q):
        self.ticket_count = q
        self.show_pick_area()

    # ─────────────────────────────────────────
    #  SCREEN 8 — Pick Area
    # ─────────────────────────────────────────
    def show_pick_area(self):
        self._clear()
        self._header(f"Seating Area — {self.selected_date}", back_cmd=self.show_pick_quantity)
        body = self._body()
        self._section_title(body, "Choose Seating Area")

        for name, cfg in self.stock_config.items():
            rem  = sum(row.count(0) for row in self.pool[self.selected_date][name])
            card = F(body, bg=BG_CARD)
            card.pack(fill="x", pady=6)
            card.config(highlightbackground=BORDER, highlightthickness=1)
            info = F(card, bg=BG_CARD)
            info.pack(side="left", padx=18, pady=14)
            L(info, name, font=FONT_H3, fg=WHITE, bg=BG_CARD).pack(anchor="w")
            L(info, f"₩{cfg['price']:,}  ·  {rem} seats available",
              font=FONT_SMALL, fg=MUTED, bg=BG_CARD).pack(anchor="w")
            btn(card, "Enter →",
                lambda n=name: self._choose_area(n),
                w=12, h=1).pack(side="right", padx=16, pady=14)

    def _choose_area(self, name):
        self.selected_area  = name
        self.selected_seats = []
        self.show_seat_grid()

    # ─────────────────────────────────────────
    #  SCREEN 9 — Seat Grid
    # ─────────────────────────────────────────
    def show_seat_grid(self):
        self._clear()
        area_name = self.selected_area
        cfg       = self.stock_config[area_name]
        rows, cols = cfg["rows"], cfg["cols"]

        # header with back
        bar = F(self.root, bg=BG_CARD)
        bar.pack(fill="x")
        row = F(bar, bg=BG_CARD)
        row.pack(fill="x", padx=24, pady=14)
        back_btn(row, self.show_pick_area).pack(side="left", padx=(0,16))
        L(row, "NOL",    font=("Segoe UI",17,"bold"), fg=ORANGE, bg=BG_CARD).pack(side="left")
        L(row, " World", font=("Segoe UI",17,"bold"), fg=WHITE,  bg=BG_CARD).pack(side="left")
        self._seat_status = tk.Label(row,
            text=f"0 / {self.ticket_count} selected",
            font=FONT_SMALL, fg=ORANGE, bg=BG_CARD)
        self._seat_status.pack(side="right")
        L(bar, area_name, font=FONT_SMALL, fg=MUTED, bg=BG_CARD).pack(anchor="w", padx=24, pady=(0,10))
        tk.Frame(self.root, bg=ORANGE, height=2).pack(fill="x")

        # legend
        leg = F(self.root, bg=BG_DARK)
        leg.pack(anchor="w", padx=18, pady=8)
        for color, label in [(SUCCESS,"Available"), (BG_SURFACE,"Taken"), (ORANGE,"Selected")]:
            tk.Label(leg, bg=color, width=2, height=1).pack(side="left", padx=(8,2))
            L(leg, label, font=FONT_SMALL, fg=MUTED, bg=BG_DARK).pack(side="left", padx=(0,10))

        # canvas
        CELL   = max(18, min(26, 520 // cols))
        grid_w = cols * CELL + 20
        grid_h = rows * CELL + 20

        canvas_frame = F(self.root, bg=BG_DARK)
        canvas_frame.pack(fill="both", expand=True, padx=8)

        canvas = tk.Canvas(canvas_frame, bg=BG_DARK, highlightthickness=0,
                           scrollregion=(0,0,grid_w,grid_h))

        vbar = tk.Scrollbar(canvas_frame, orient="vertical",   command=canvas.yview)
        hbar = tk.Scrollbar(canvas_frame, orient="horizontal", command=canvas.xview)
        canvas.config(yscrollcommand=vbar.set, xscrollcommand=hbar.set)

        vbar.pack(side="right", fill="y")
        hbar.pack(side="bottom", fill="x")
        canvas.pack(fill="both", expand=True)

        rects = [[None]*cols for _ in range(rows)]
        self._seat_active = True   # flag to stop sync when leaving

        def draw_all():
            for rr in range(rows):
                for cc in range(cols):
                    x1 = cc*CELL+10; y1 = rr*CELL+10
                    x2 = x1+CELL-2;  y2 = y1+CELL-2
                    if rects[rr][cc] is None:
                        rects[rr][cc] = canvas.create_rectangle(
                            x1,y1,x2,y2, outline=BG_DARK, width=1)
                    val  = self.pool[self.selected_date][area_name][rr][cc]
                    fill = (ORANGE     if (rr,cc) in self.selected_seats else
                            BG_SURFACE if val==1 else SUCCESS)
                    canvas.itemconfig(rects[rr][cc], fill=fill)

        def on_click(event):
            cx = canvas.canvasx(event.x)
            cy = canvas.canvasy(event.y)
            cc = int((cx-10)//CELL)
            rr = int((cy-10)//CELL)
            if 0<=rr<rows and 0<=cc<cols:
                if self.pool[self.selected_date][area_name][rr][cc] == 0:
                    if (rr,cc) not in self.selected_seats:
                        self.selected_seats.append((rr,cc))
                        self._seat_status.config(
                            text=f"{len(self.selected_seats)} / {self.ticket_count} selected")
                        draw_all()
                        if len(self.selected_seats) == self.ticket_count:
                            self._seat_active = False
                            self.root.after(200, self.show_payment)
                else:
                    # inline flash: show error in seat status label
                    self._seat_status.config(text="⚠ Bot took that seat!", fg=DANGER)
                    self.root.after(1500, lambda: self._seat_status.config(
                        text=f"{len(self.selected_seats)} / {self.ticket_count} selected",
                        fg=ORANGE))

        canvas.bind("<Button-1>", on_click)

        def sync():
            if not self._seat_active:
                return
            self._bot_snatch(5 * self.difficulty_mult * 14)
            draw_all()
            self.root.after(300, sync)

        draw_all()
        sync()

    # ─────────────────────────────────────────
    #  SCREEN 10 — Payment
    # ─────────────────────────────────────────
    def show_payment(self):
        self._clear()
        self._header("Complete Payment",
                     back_cmd=lambda: [setattr(self,"_seat_active",True),
                                       self.show_seat_grid()])
        body = self._body()

        self._pay_code = "".join(random.choices(string.digits, k=4))
        total = self.stock_config[self.selected_area]["price"] * self.ticket_count

        # summary card
        summary = F(body, bg=BG_CARD)
        summary.pack(fill="x", pady=(0,16))
        summary.config(highlightbackground=BORDER, highlightthickness=1)
        s_inner = F(summary, bg=BG_CARD)
        s_inner.pack(padx=20, pady=14, fill="x")
        for label, val in [
            ("Artist",  self.artist_name),
            ("Date",    self.selected_date),
            ("Area",    self.selected_area),
            ("Tickets", str(self.ticket_count)),
            ("Total",   f"₩{total:,}"),
        ]:
            r = F(s_inner, bg=BG_CARD)
            r.pack(fill="x", pady=2)
            L(r, label, font=FONT_SMALL, fg=MUTED,  bg=BG_CARD, width=10, anchor="w").pack(side="left")
            L(r, val,   font=FONT_BODY,  fg=WHITE,  bg=BG_CARD).pack(side="left")

        divider(body)

        # authorization code display
        code_row = F(body, bg=BG_SURFACE)
        code_row.pack(fill="x", pady=(0,16))
        code_row.config(highlightbackground=BORDER, highlightthickness=1)
        L(code_row, "Authorization Code", font=FONT_SMALL, fg=MUTED, bg=BG_SURFACE).pack(
            side="left", padx=16, pady=14)
        tk.Label(code_row, text=self._pay_code, font=("Consolas",26,"bold"),
                 fg=ORANGE, bg=BG_SURFACE).pack(side="right", padx=20)

        # input field
        L(body, "Enter the 4-digit code to confirm payment:",
          font=FONT_SMALL, fg=MUTED, bg=BG_DARK).pack(anchor="w", pady=(0,4))
        v_code = tk.StringVar()
        code_entry = entry(body, v_code, w=12, large=True, center=True)
        code_entry.pack(anchor="w")
        code_entry.focus_set()

        self._pay_err = err_label(body)
        self._pay_err.pack(anchor="w", pady=(6,0))

        def confirm(e=None):
            ans = v_code.get().strip()
            self._bot_snatch(25 * self.difficulty_mult * 14)
            if ans == self._pay_code:
                valid = all(
                    self.pool[self.selected_date][self.selected_area][r][c] == 0
                    for r,c in self.selected_seats
                )
                if valid:
                    self.show_ticket()
                else:
                    self._pay_err.config(text="⚠ Seats were taken during payment! Rejoining queue…")
                    self.root.after(1800, self.show_queue)
            else:
                self._pay_err.config(text="Wrong code — please try again.")
                v_code.set("")
                code_entry.focus_set()

        code_entry.bind("<Return>", confirm)
        btn(body, "Pay Now  →", confirm, w=22, h=2).pack(anchor="w", pady=14)

    # ─────────────────────────────────────────
    #  SCREEN 11 — Success
    # ─────────────────────────────────────────
    def show_ticket(self):
        self.game_active = False
        duration = time.time() - self.press_go_time
        score    = max(0, 100 - int(duration//2) - self.stress_level)
        self._clear()
        self._header("Booking Confirmed", back_cmd=self.show_difficulty)
        body = self._body()

        # success banner
        banner = F(body, bg="#0D2B1A")
        banner.pack(fill="x", pady=(0,16))
        banner.config(highlightbackground=SUCCESS, highlightthickness=1)
        L(banner, "🎫  Booking Successful!", font=FONT_H2,
          fg=SUCCESS, bg="#0D2B1A").pack(padx=20, pady=14)

        # ticket card
        card = F(body, bg=BG_CARD)
        card.pack(fill="x")
        card.config(highlightbackground=BORDER, highlightthickness=1)

        self.photo_lbl = tk.Label(card, text="[ Upload Artist Photo ]",
                                  bg=BG_SURFACE, fg=MUTED, font=FONT_SMALL,
                                  width=60, height=8)
        self.photo_lbl.pack(padx=16, pady=14, fill="x")

        divider(card)

        info = F(card, bg=BG_CARD)
        info.pack(padx=20, pady=12, fill="x")
        for label, val in [
            ("Artist",  self.artist_name),
            ("Date",    self.selected_date),
            ("Area",    self.selected_area),
            ("Tickets", str(self.ticket_count)),
            ("Score",   f"{score} pts"),
            ("Stress",  f"{self.stress_level}/30"),
        ]:
            r = F(info, bg=BG_CARD)
            r.pack(fill="x", pady=2)
            L(r, label, font=FONT_SMALL, fg=MUTED,  bg=BG_CARD, width=12, anchor="w").pack(side="left")
            L(r, val,   font=FONT_BODY,  fg=WHITE,  bg=BG_CARD).pack(side="left")

        # actions
        acts = F(body, bg=BG_DARK)
        acts.pack(pady=20)
        btn(acts, "Upload Photo",
            self._upload, bg=BG_SURFACE, fg=WHITE, w=16, h=1).pack(side="left", padx=6)
        btn(acts, "Play Again  →",
            self.show_difficulty, w=16, h=1).pack(side="left", padx=6)

    def _upload(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.gif")])
        if path and Image:
            img   = Image.open(path)
            w, h  = img.size
            img   = img.resize((480, int(h*480/w)), Image.LANCZOS)
            self.tk_img = ImageTk.PhotoImage(img)
            self.photo_lbl.config(image=self.tk_img, text="")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()