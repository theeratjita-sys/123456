import pgzrun
import random
import os

WIDTH = 500
HEIGHT = 480
GROUND = 430

# สร้างดวงดาวสำหรับพื้นหลัง (x, y, ขนาด, ความเร็ว)
stars = [
    [random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3), random.uniform(0.5, 2.0)]
    for _ in range(60)
]

class Player:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.speed = speed
        self.alive = True
        
    def move(self, dx):
        self.x += dx
        if self.x > WIDTH - 40:
            self.x = WIDTH - 40
        if self.x < 40:
            self.x = 40

    def move_Y(self, dy):
        self.y += dy
        if self.y < -HEIGHT + 100:
            self.y = -HEIGHT + 100
        if self.y > 50:
            self.y = 50

    def mydraw(self):
        screen.draw.filled_rect(Rect((self.x - 40, GROUND - 22 + self.y), (80, 26)), "steelblue")
        screen.draw.filled_rect(Rect((self.x - 26, GROUND - 34 + self.y), (52, 14)), "Lightsteelblue")
        screen.draw.filled_rect(Rect((self.x - 6, GROUND - 68 + self.y), (12, 36)), "gainsboro")


class Bullet:
    def __init__(self, x, y, colour, speed, dmg):
        self.x = x
        self.y = y
        self.colour = colour
        self.alive = True
        self.speed = speed
        self.dmg = dmg

    def move(self):
        self.y -= self.speed

    def draw(self):
        screen.draw.filled_rect(Rect((self.x - 3, self.y - 12), (6, 18)), self.colour)

    def is_on_screen(self):
        return self.y >= -20


class HollowPurple:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 65
        self.speed = 9
        self.active = True

    def move(self):
        self.y -= self.speed
        if self.y < -self.radius - 20:
            self.active = False

    def draw(self):
        # วาดออร่าสีม่วงซ้อนกัน 4 ชั้นให้ดูมีพลัง
        screen.draw.filled_circle((self.x, self.y), self.radius + 12, "indigo")
        screen.draw.filled_circle((self.x, self.y), self.radius, "darkorchid")
        screen.draw.filled_circle((self.x, self.y), self.radius - 22, "violet")
        screen.draw.filled_circle((self.x, self.y), self.radius - 42, "white")


class Enemy:
    def __init__(self, x, speed):
        self.x = x
        self.y = -20
        self.speed = speed
        self.alive = True
        self.hp = 1
        self.w = 36
        self.h = 28

    def draw(self):
        screen.draw.filled_rect(Rect((self.x - 18, self.y + 14), (36, 28)), "indianred")
        screen.draw.filled_rect(Rect((self.x - 8, self.y + 14), (16, 8)), "darkred")

    def move(self):
        self.y += self.speed

    def take_hit(self, dmg=1):
        self.hp = self.hp - dmg
        if self.hp <= 0:
            self.alive = False

    def point(self):
        return 10


class Boss(Enemy):
    def __init__(self, x, speed):
        super().__init__(x, speed)
        self.hp = 12
        self.w = 110
        self.h = 60

    def draw(self):
        screen.draw.filled_rect(Rect((self.x - 55, self.y - 30), (110, 60)), "darkorchid")
        screen.draw.filled_rect(Rect((self.x - 40, self.y - 18), (80, 16)), "orchid")
        screen.draw.text(str(self.hp), center=(self.x, self.y + 12), fontsize=34, color="white")

    def point(self):
        return 200


def hit(bullet, enemy):
    if abs(bullet.x - enemy.x) < enemy.w / 2 + 3:
        if abs(bullet.y - enemy.y) < enemy.h / 2 + 9:
            return True
    return False


def wave_speed(w):
    speed = 1 + (w * 0.4)
    if speed > 4:
        speed = 4
    return speed


def wave_gap(w):
    gap = 60 - (w * 4)
    if gap < 15:
        gap = 15
    return gap


# ===========================================================
PROFILE_FILE = "PROFILE_FILE.TXT"

def load_profile():
    if not os.path.exists(PROFILE_FILE):
        return 0, 0, 1, 1, 1, 1
    with open(PROFILE_FILE) as f:
        text = f.read().strip()
    if text == "":
        return 0, 0, 1, 1, 1, 1
    data = text.split(",")
    if len(data) != 6:
        return 0, 0, 1, 1, 1, 1
    return (
        int(data[0]), int(data[1]), int(data[2]), int(data[3]), int(data[4]), int(data[5])
    )

def save_profile(best, coins, hp_lv, dmg_lvl, bspeed_lv, rate_lv):
    with open(PROFILE_FILE, "w") as f:
        # แก้ไขลำดับการเซฟให้ตรงกับ load_profile
        line = f"{best},{coins},{hp_lv},{dmg_lvl},{bspeed_lv},{rate_lv}"
        f.write(line)

def get_max_hp():
    return 8 + (hp_lv * 2)

def get_bullet_dmg():
    return dmg_lv

def get_bullet_speed():
    return 7 + (bspeed_lv * 2)

def get_cooldown():
    cd = 14 - (rate_lv * 2)
    if cd < 4:
        cd = 4
    return cd

# ==================================================
best, coins, hp_lv, dmg_lv, bspeed_lv, rate_lv = load_profile()
earned_coins = 0

human = Player(250, 0, 6)

bullets_group = []
hollow_purples = []
cool = 0
bullets = 0
moveback = 0
George = 3
e_cooldown = 0

enemies = []
timer = 0
wave = 1
left_to_spawn = 6

score = 0
max_hp = get_max_hp()
base_hp = max_hp
game_over = False


def start_new_game():
    global game_over, score, max_hp, base_hp, wave, left_to_spawn
    global enemies, bullets_group, hollow_purples, human, George, earned_coins
    game_over = False
    score = 0
    earned_coins = 0
    max_hp = get_max_hp()
    base_hp = max_hp
    wave = 1
    left_to_spawn = 6
    enemies = []
    bullets_group = []
    hollow_purples = []
    human.x = 250
    human.y = 0
    George = 3


def on_key_down(key):
    global game_over, coins, hp_lv, max_hp, bspeed_lv, rate_lv, dmg_lv

    if game_over:
        # กด 1 อัปเกรด Max HP (ใช้ 10 เหรียญ)
        if key == keys.K_1 and coins >= 10:
            coins -= 10
            hp_lv += 1
            max_hp = get_max_hp()
            save_profile(best, coins, hp_lv, dmg_lv, bspeed_lv, rate_lv)

        # กด 2 อัปเกรดความเร็วกระสุน (ใช้ 10 เหรียญ)
        elif key == keys.K_2 and coins >= 10:
            coins -= 10
            bspeed_lv += 1
            save_profile(best, coins, hp_lv, dmg_lv, bspeed_lv, rate_lv)

        # กด 3 อัปเกรดยิงรัว (ใช้ 10 เหรียญ, ตันที่ Lv.5)
        elif key == keys.K_3 and coins >= 10 and rate_lv < 5:
            coins -= 10
            rate_lv += 1
            save_profile(best, coins, hp_lv, dmg_lv, bspeed_lv, rate_lv)

        # กด 4 อัปเกรดดาเมจกระสุน (ใช้ 15 เหรียญ)
        elif key == keys.K_4 and coins >= 15:
            coins -= 15
            dmg_lv += 1
            save_profile(best, coins, hp_lv, dmg_lv, bspeed_lv, rate_lv)

        # กด ENTER เพื่อเริ่มเล่นใหม่
        elif key == keys.RETURN:
            start_new_game()


def draw():
    # พื้นหลังสีอวกาศเข้ม
    screen.fill((10, 10, 20))
    
    # วาดดวงดาว
    for s in stars:
        star_color = "white" if s[2] == 3 else "lightgray"
        screen.draw.filled_circle((s[0], s[1]), s[2], star_color)

    # พื้นด้านล่าง
    screen.draw.filled_rect(Rect((0, GROUND + 4), (WIDTH, HEIGHT - GROUND)), (38, 42, 56))
    
    human.mydraw()

    for b in bullets_group:
        b.draw()

    for e in enemies:
        e.draw()

    # วาดลูกบอล Hollow Purple ทับด้านบน
    for hp_ball in hollow_purples:
        hp_ball.draw()

    # แสดงข้อมูลบนหน้าจอ
    screen.draw.text(
        f"Wave: {wave}  Score: {score}  Coins: {coins}\nHollow Purple [E]: {George}",
        (15, 15),
        fontsize=20,
        color="white"
    )

    # หลอดเลือดฐานทัพ
    screen.draw.filled_rect(Rect((WIDTH - 200, 16), (185, 18)), "dimgray")
    hp_colour = "limegreen"
    if base_hp < max_hp * 0.35:
        hp_colour = "red"
    screen.draw.filled_rect(
        Rect((WIDTH - 200, 16), ((max(0, base_hp) / max_hp * 185), 18)), hp_colour
    )

    # หน้าจอ Game Over และร้านค้าอัปเกรด
    if game_over:
        screen.draw.filled_rect(Rect((30, 60), (WIDTH - 60, HEIGHT - 100)), (20, 20, 35))
        screen.draw.text("GAME OVER", center=(WIDTH / 2, 100), fontsize=55, color="orangered")
        screen.draw.text(f"Score: {score} (+{earned_coins} coins)  |  Best: {best}", center=(WIDTH / 2, 145), fontsize=22, color="white")
        screen.draw.text(f"Wallet: {coins} coins", center=(WIDTH / 2, 175), fontsize=26, color="gold")
        
        screen.draw.text(f"[1] Max HP (Lv.{hp_lv}) - 10 coins", center=(WIDTH / 2, 220), fontsize=22, color="white")
        screen.draw.text(f"[2] Bullet Speed (Lv.{bspeed_lv}) - 10 coins", center=(WIDTH / 2, 250), fontsize=22, color="white")
        rate_text = "MAX" if rate_lv >= 5 else "10 coins"
        screen.draw.text(f"[3] Fire Rate (Lv.{rate_lv}) - {rate_text}", center=(WIDTH / 2, 280), fontsize=22, color="white")
        screen.draw.text(f"[4] Bullet Damage (Lv.{dmg_lv}) - 15 coins", center=(WIDTH / 2, 310), fontsize=22, color="white")
        
        screen.draw.text("Press ENTER to Play Again", center=(WIDTH / 2, 370), fontsize=26, color="limegreen")


def update():
    global bullets_group, hollow_purples, cool, e_cooldown, enemies, timer, wave, left_to_spawn
    global bullets, moveback, score, game_over, base_hp, George, best, coins, earned_coins

    # อัปเดตการเคลื่อนที่ของดวงดาวตลอดเวลา
    for s in stars:
        s[1] += s[3]
        if s[1] > HEIGHT:
            s[1] = 0
            s[0] = random.randint(0, WIDTH)

    if game_over:
        return

    # การควบคุมตัวละคร
    if keyboard.left:
        human.move(-human.speed)
    if keyboard.right:
        human.move(human.speed)
    if keyboard.up:
        human.move_Y(-human.speed)
    if keyboard.down:
        human.move_Y(+human.speed)
    if keyboard.LSHIFT and keyboard.w:
        human.move_Y(-20)
    if keyboard.LSHIFT and keyboard.s:
        human.move_Y(20)
    if keyboard.LSHIFT and keyboard.a:
        human.move(-20)
    if keyboard.LSHIFT and keyboard.d:
        human.move(20)

    if e_cooldown > 0:
        e_cooldown -= 1

    # ปล่อยท่า Hollow Purple เมื่อกด E
    if keyboard.e and e_cooldown == 0:
        if George == 0:
            print("You don't have Hollow Purple left!")
            e_cooldown = 20
        else:
            hollow_purples.append(HollowPurple(human.x, GROUND - 60 + human.y))
            George -= 1
            e_cooldown = 30
            try:
                sounds.george.play()
            except Exception:
                pass
    
    if cool > 0:
        cool -= 1

    # ยิงกระสุนปกติ
    if keyboard.space:
        if cool == 0:
            x = random.randint(1, 2)
            colour = "gold" if x == 1 else "lavender"

            bullets += 1
            if bullets == 15:
                colour = "purple"
                bullets = 0
            try:
                sounds.laser.play()
            except Exception:
                pass
            bullets_group.append(Bullet(human.x, GROUND - 60 + human.y, colour, get_bullet_speed(), get_bullet_dmg()))
            cool = get_cooldown()
                      
    for b in bullets_group:
        b.move()

    bullets_group = [b for b in bullets_group if b.is_on_screen()]

    # อัปเดตการเคลื่อนที่และดาเมจของ Hollow Purple
    for hp_ball in hollow_purples:
        hp_ball.move()
        for e in enemies:
            if e.alive:
                dist = ((hp_ball.x - e.x) ** 2 + (hp_ball.y - e.y) ** 2) ** 0.5
                if dist < hp_ball.radius + (e.w / 2):
                    e.alive = False
                    score += e.point()

    hollow_purples = [hp_ball for hp_ball in hollow_purples if hp_ball.active]

    # สร้างศัตรูตาม Wave
    if left_to_spawn > 0:
        timer += 1
        if timer >= wave_gap(wave):
            if wave >= 3 and left_to_spawn == 6:
                enemies.append(Boss(random.randint(120, WIDTH - 120), wave_speed(wave - 2)))
            else:
                enemies.append(Enemy(random.randint(60, WIDTH - 60), wave_speed(wave)))
            left_to_spawn -= 1
            timer = 0

    # การเคลื่อนที่ของศัตรู (กด Q ย้อนเวลา)
    for e in enemies:
        if keyboard.q:
            e.y -= e.speed
            moveback += 1
            if moveback == 3:
                e.move()
                moveback = 0
            try:
                sounds.giorono.play()
            except Exception:
                pass
        else:
            e.move()

    # เช็กกระสุนชนศัตรู
    for b in bullets_group:
        if b.alive:
            for e in enemies:
                if e.alive and hit(b, e):
                    b.alive = False
                    e.take_hit(b.dmg)
                    if not e.alive:
                        score += e.point()
                
    # เช็กศัตรูหลุดถึงฐาน
    alive = []
    for e in enemies:
        if e.alive:
            if e.y > GROUND:
                base_hp -= 1
            else:
                alive.append(e)
            
    enemies = alive

    # เช็กเงื่อนไข Game Over
    if base_hp <= 0:
        game_over = True
        earned_coins = score // 10
        coins += earned_coins
        if score > best:
            best = score
        save_profile(best, coins, hp_lv, dmg_lv, bspeed_lv, rate_lv)

    # ขึ้น Wave ถัดไป
    if left_to_spawn == 0 and len(enemies) == 0:
        wave += 1
        left_to_spawn = 5 + wave

pgzrun.go()