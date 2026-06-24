import turtle
import random
import time

# ====================== 窗口与区域划分 ======================
win = turtle.Screen()
win.title("贪吃蛇完整版")
win.bgcolor("#000000")
win.setup(620, 680)
win.tracer(0)

# 计分区在上，游戏区独立分隔
SCORE_AREA_Y = 310
GAME_MAX_Y = 270
GAME_MIN_Y = -270
GAME_MAX_X = 270
GAME_MIN_X = -270

# 全局游戏变量
speed = 0.12
score = 0
highest_score = 0
snake_body = []
extra_food_list = []
food_color_list = ["red", "blue", "yellow"]
grow_count = 0

# 迷宫专属变量
in_maze = False
portal_exist = False
next_maze_target = 300
maze_walls = []

# ====================== 蛇头初始化 ======================
snake_head = turtle.Turtle()
snake_head.speed(0)
snake_head.shape("square")
snake_head.color("#2ecc71")
snake_head.penup()
snake_head.goto(0, 0)
snake_head.dir = "stop"

# ====================== 基础食物 ======================
main_food = turtle.Turtle()
main_food.speed(0)
main_food.shape("circle")
main_food.penup()

# ====================== 双向传送门 ======================
into_portal = turtle.Turtle()
into_portal.speed(0)
into_portal.shape("circle")
into_portal.color("#9b59b6")
into_portal.shapesize(1.6, 1.6)
into_portal.penup()
into_portal.hideturtle()

out_portal = turtle.Turtle()
out_portal.speed(0)
out_portal.shape("circle")
out_portal.color("#f39c12")
out_portal.shapesize(1.6, 1.6)
out_portal.penup()
out_portal.hideturtle()

# ====================== 计分文字 ======================
score_pen = turtle.Turtle()
score_pen.speed(0)
score_pen.color("white")
score_pen.penup()
score_pen.hideturtle()
score_pen.goto(0, SCORE_AREA_Y)
score_pen.write(f"分数：0   最高分：0", align="center", font=("微软雅黑", 22, "bold"))

# ====================== 方向控制 ======================
def move_up():
    if snake_head.dir != "down":
        snake_head.dir = "up"

def move_down():
    if snake_head.dir != "up":
        snake_head.dir = "down"

def move_left():
    if snake_head.dir != "right":
        snake_head.dir = "left"

def move_right():
    if snake_head.dir != "left":
        snake_head.dir = "right"

# 蛇移动逻辑
def snake_move():
    if snake_head.dir == "up":
        snake_head.sety(snake_head.ycor() + 20)
    elif snake_head.dir == "down":
        snake_head.sety(snake_head.ycor() - 20)
    elif snake_head.dir == "left":
        snake_head.setx(snake_head.xcor() - 20)
    elif snake_head.dir == "right":
        snake_head.setx(snake_head.xcor() + 20)

# ====================== 安全生成食物 ======================
def get_safe_pos():
    while True:
        rand_x = random.randrange(GAME_MIN_X+20, GAME_MAX_X-20, 20)
        rand_y = random.randrange(GAME_MIN_Y+20, GAME_MAX_Y-20, 20)
        safe_flag = True
        if snake_head.distance(rand_x, rand_y) < 25:
            safe_flag = False
        for body in snake_body:
            if body.distance(rand_x, rand_y) < 25:
                safe_flag = False
        if safe_flag:
            return rand_x, rand_y

def create_main_food():
    x, y = get_safe_pos()
    main_food.goto(x, y)
    chose_color = random.choice(food_color_list)
    main_food.color(chose_color)
    return chose_color

def split_food():
    for _ in range(5):
        new_food = turtle.Turtle()
        new_food.speed(0)
        new_food.shape("circle")
        new_food.color("yellow")
        new_food.penup()
        new_food.goto(get_safe_pos())
        extra_food_list.append(new_food)

# ====================== 迷宫搭建 ======================
def build_maze():
    global maze_walls
    for wall in maze_walls:
        wall.goto(1000,1000)
    maze_walls.clear()

    wall = turtle.Turtle()
    wall.speed(0)
    wall.shape("square")
    wall.color("#7f8c8d")
    wall.penup()

    maze_points = []
    for x in range(-260, 261, 20):
        maze_points.append((x, 220))
        maze_points.append((x, -220))
    for y in range(-220, 221, 20):
        maze_points.append((-260, y))
        maze_points.append((260, y))
    for y in range(-180, 181, 20):
        maze_points.append((0, y))

    for pos in maze_points:
        wall.goto(pos)
        maze_walls.append(wall.clone())

def create_maze_food():
    if len(extra_food_list) > 15:
        return
    mx = snake_head.xcor() + 40
    my = snake_head.ycor()
    if GAME_MIN_X < mx < GAME_MAX_X and GAME_MIN_Y < my < GAME_MAX_Y:
        temp_food = turtle.Turtle()
        temp_food.speed(0)
        temp_food.shape("circle")
        temp_food.color("white")
        temp_food.penup()
        temp_food.goto(mx, my)
        extra_food_list.append(temp_food)

# ====================== 进出迷宫逻辑 ======================
def enter_maze():
    global in_maze
    in_maze = True
    build_maze()
    snake_head.goto(-240, 200)
    snake_head.dir = "right"
    out_portal.goto(240, -200)
    out_portal.showturtle()

def exit_maze():
    global in_maze, portal_exist
    in_maze = False
    portal_exist = False
    for wall in maze_walls:
        wall.goto(1000,1000)
    maze_walls.clear()
    out_portal.hideturtle()
    snake_head.goto(0,0)
    snake_head.dir = "stop"
    global next_maze_target
    next_maze_target += 300

# ====================== 游戏重置 ======================
def game_restart():
    global score, speed, in_maze, portal_exist, next_maze_target, grow_count
    time.sleep(1)
    snake_head.goto(0,0)
    snake_head.dir = "stop"

    for b in snake_body:
        b.goto(1000,1000)
    snake_body.clear()

    for f in extra_food_list:
        f.goto(1000,1000)
    extra_food_list.clear()

    for w in maze_walls:
        w.goto(1000,1000)
    maze_walls.clear()

    into_portal.hideturtle()
    out_portal.hideturtle()

    score = 0
    speed = 0.12
    in_maze = False
    portal_exist = False
    next_maze_target = 300
    grow_count = 0

    score_pen.clear()
    score_pen.write(f"分数：{score}   最高分：{highest_score}", align="center", font=("微软雅黑", 22, "bold"))

# ====================== 键盘监听 ======================
win.listen()
win.onkeypress(move_up, "Up")
win.onkeypress(move_down, "Down")
win.onkeypress(move_left, "Left")
win.onkeypress(move_right, "Right")

now_food_type = create_main_food()

# ====================== 主游戏循环（顺序大改！） ======================
while True:
    win.update()

    # 1. 先处理边界、迷宫、传送门逻辑
    if in_maze:
        if snake_head.xcor()>260 or snake_head.xcor()<-260 or snake_head.ycor()>220 or snake_head.ycor()<-220:
            game_restart()
        for wall in maze_walls:
            if wall.distance(snake_head) < 22:
                game_restart()
        create_maze_food()
    else:
        if snake_head.xcor()>GAME_MAX_X or snake_head.xcor()<GAME_MIN_X or snake_head.ycor()>GAME_MAX_Y or snake_head.ycor()<GAME_MIN_Y:
            game_restart()

    if not in_maze and not portal_exist and score >= next_maze_target:
        into_portal.goto(220,220)
        into_portal.showturtle()
        portal_exist = True

    if not in_maze and portal_exist:
        if snake_head.distance(into_portal) < 28:
            enter_maze()

    if in_maze:
        if snake_head.distance(out_portal) < 28:
            exit_maze()

    # 2. 吃食物只加分+记生长，**绝不立刻生成身体**
    if snake_head.distance(main_food) < 22:
        score += 10
        if score > highest_score:
            highest_score = score
        if now_food_type == "red":
            speed = max(0.03, speed - 0.01)
        elif now_food_type == "blue":
            speed = min(0.3, speed + 0.01)
        elif now_food_type == "yellow":
            split_food()
        grow_count += 1
        now_food_type = create_main_food()
        score_pen.clear()
        score_pen.write(f"分数：{score}   最高分：{highest_score}", align="center", font=("微软雅黑", 22, "bold"))

    for food in extra_food_list[:]:
        if snake_head.distance(food) < 22:
            score += 10
            if score > highest_score:
                highest_score = score
            grow_count += 1
            food.goto(1000,1000)
            extra_food_list.remove(food)
            score_pen.clear()
            score_pen.write(f"分数：{score}   最高分：{highest_score}", align="center", font=("微软雅黑", 22, "bold"))

    # 3. 优先执行蛇身跟随
    for i in range(len(snake_body)-1, 0, -1):
        snake_body[i].goto(snake_body[i-1].xcor(), snake_body[i-1].ycor())
    if len(snake_body) > 0:
        snake_body[0].goto(snake_head.xcor(), snake_head.ycor())

    # 4. 移动蛇头
    if snake_head.dir != "stop":
        snake_move()

    # 5. 移动完成后再长出身体（此时位置错开，不会撞头）
    if grow_count > 0:
        new_body = turtle.Turtle()
        new_body.speed(0)
        new_body.shape("square")
        new_body.color("#27ae60")
        new_body.penup()
        # 新身体生成在最后一节尾巴位置，不在蛇头
        if len(snake_body) > 0:
            new_body.goto(snake_body[-1].xcor(), snake_body[-1].ycor())
        else:
            new_body.goto(snake_head.xcor(), snake_head.ycor())
        snake_body.append(new_body)
        grow_count -= 1

    # 6. 最后再检测撞自己（顺序放到最后）
    for body in snake_body:
        if body.distance(snake_head) < 20:
            game_restart()

    time.sleep(speed)