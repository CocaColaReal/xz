import sys
import math
import random
import pygame

pygame.init()

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Арабська Рулетка")

# ─── Кольори ───────────────────────────────────────────────
BG_COLOR        = pygame.Color("#1a1a1a")
PANEL_COLOR     = pygame.Color("#2a1f0f")
SHAURMA_COLOR   = pygame.Color("#f2d194")
LINE_COLOR      = pygame.Color("#a67c52")
GREEN_BIT       = pygame.Color("#4caf50")
BROWN_BIT1      = pygame.Color("#8d4925")
BROWN_BIT2      = pygame.Color("#a0522d")
SAUCE_COLOR     = pygame.Color("#cc2200")
GOLD_COLOR      = pygame.Color("#ffcc00")
WHITE_COLOR     = pygame.Color("#ffffff")
RED_COLOR       = pygame.Color("#e03030")
DARK_GOLD       = pygame.Color("#a08000")
BTN_HOVER       = pygame.Color("#3d2a00")
BTN_NORMAL      = pygame.Color("#2a1800")
BTN_BORDER      = pygame.Color("#c9960c")
POISON_COLOR    = pygame.Color("#7cfc00")
SAFE_COLOR      = pygame.Color("#4caf50")
GRAY_COLOR      = pygame.Color("#555555")
INPUT_BG        = pygame.Color("#1e1200")
INPUT_ACTIVE    = pygame.Color("#3a2500")

# ─── Шрифти ────────────────────────────────────────────────
font_title   = pygame.font.SysFont("Verdana", 30, bold=True, italic=True)
font_big     = pygame.font.SysFont("Verdana", 22, bold=True)
font_mid     = pygame.font.SysFont("Verdana", 17)
font_small   = pygame.font.SysFont("Verdana", 13)
font_footer  = pygame.font.SysFont("Verdana", 12)
font_btn     = pygame.font.SysFont("Verdana", 16, bold=True)
font_input   = pygame.font.SysFont("Verdana", 18)

# ─── Стани гри ─────────────────────────────────────────────
STATE_MENU      = "menu"
STATE_LANG      = "lang"
STATE_NAME      = "name"
STATE_MAIN      = "main"
STATE_RESULT    = "result"
STATE_GAMEOVER  = "gameover"
STATE_WIN       = "win"

# ─── Глобальні змінні ──────────────────────────────────────
state           = STATE_MENU
player_name     = ""
ammo            = []
input_text      = ""
input_active    = False
message_log     = []
cursor_visible  = True
cursor_timer    = 0
result_msg      = ""
result_color    = WHITE_COLOR
pending_enemy   = False
show_ammo       = False


def ammor():
    global ammo
    ammo = [random.randint(0, 1) for _ in range(6)]


def add_log(msg, color=None):
    if color is None:
        color = WHITE_COLOR
    message_log.append((msg, color))
    if len(message_log) > 6:
        message_log.pop(0)



def draw_shaurma(cx, cy, scale=1.0):
    s = scale

    body_w = int(90 * s)
    body_h = int(240 * s)
    body_rect = pygame.Rect(cx - body_w // 2, cy - body_h // 2, body_w, body_h)
    pygame.draw.rect(screen, SHAURMA_COLOR, body_rect)

    pygame.draw.circle(screen, SHAURMA_COLOR, (cx, cy - body_h // 2), body_w // 2)
    pygame.draw.circle(screen, SHAURMA_COLOR, (cx, cy + body_h // 2), body_w // 2)


    for i in range(6):
        y_off = int(-90 * s) + i * int(38 * s)
        sx = cx - int(42 * s)
        ex = cx + int(42 * s)
        pygame.draw.line(screen, LINE_COLOR,
                         (sx, cy + y_off),
                         (ex, cy + y_off + int(8 * s)), max(1, int(3 * s)))


    for i in range(3):
        ox = int((-30 + i * 30) * s)
        pygame.draw.circle(screen, GREEN_BIT,
                           (cx + ox, cy - int(115 * s)), int(12 * s))

    pygame.draw.circle(screen, BROWN_BIT1, (cx - int(18 * s), cy - int(100 * s)), int(14 * s))
    pygame.draw.circle(screen, BROWN_BIT2, (cx + int(18 * s), cy - int(100 * s)), int(14 * s))


    pts = []
    for step in range(0, 80):
        x = cx - int(40 * s) + int(step * s)
        y = (cy - int(90 * s)) + int(math.sin(step * 0.18) * 9 * s)
        pts.append((x, y))
    if len(pts) > 1:
        pygame.draw.lines(screen, SAUCE_COLOR, False, pts, max(1, int(4 * s)))



def draw_drum(cx, cy):
    radius = 60
    pygame.draw.circle(screen, PANEL_COLOR, (cx, cy), radius + 8)
    pygame.draw.circle(screen, BTN_BORDER, (cx, cy), radius + 8, 2)
    for i, bullet in enumerate(ammo):
        angle = math.radians(i * 60 - 90)
        bx = cx + int(radius * math.cos(angle))
        by = cy + int(radius * math.sin(angle))
        color = POISON_COLOR if bullet == 1 else GRAY_COLOR
        pygame.draw.circle(screen, color, (bx, by), 10)
        pygame.draw.circle(screen, WHITE_COLOR, (bx, by), 10, 1)
        label = font_small.render(str(i + 1), True, BG_COLOR)
        screen.blit(label, (bx - label.get_width() // 2, by - label.get_height() // 2))



class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def hovered(self):
        return self.rect.collidepoint(pygame.mouse.get_pos())

    def draw(self, surface, disabled=False):
        if disabled:
            bg = GRAY_COLOR
            tc = pygame.Color("#999999")
            bc = GRAY_COLOR
        elif self.hovered():
            bg = BTN_HOVER
            tc = GOLD_COLOR
            bc = GOLD_COLOR
        else:
            bg = BTN_NORMAL
            tc = WHITE_COLOR
            bc = BTN_BORDER

        pygame.draw.rect(surface, bg, self.rect, border_radius=6)
        pygame.draw.rect(surface, bc, self.rect, 2, border_radius=6)
        lbl = font_btn.render(self.text, True, tc)
        surface.blit(lbl, (self.rect.centerx - lbl.get_width() // 2,
                           self.rect.centery - lbl.get_height() // 2))

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and self.hovered())



class InputBox:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.active = False
        self.text = ""

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key not in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if len(self.text) < 20:
                    self.text += event.unicode
            else:
                return True
        return False

    def draw(self, surface, cursor=True):
        bg = INPUT_ACTIVE if self.active else INPUT_BG
        pygame.draw.rect(surface, bg, self.rect, border_radius=5)
        pygame.draw.rect(surface, BTN_BORDER if self.active else GRAY_COLOR,
                         self.rect, 2, border_radius=5)
        disp = self.text + ("|" if self.active and cursor else "")
        lbl = font_input.render(disp, True, WHITE_COLOR)
        surface.blit(lbl, (self.rect.x + 8, self.rect.centery - lbl.get_height() // 2))


# ─── Допоміжна: текст по центру ────────────────────────────
def draw_centered(text, font, color, y, surface=None):
    if surface is None:
        surface = screen
    lbl = font.render(text, True, color)
    surface.blit(lbl, (SCREEN_WIDTH // 2 - lbl.get_width() // 2, y))


def draw_ornament_line(y, color=DARK_GOLD):
    pygame.draw.line(screen, color, (40, y), (SCREEN_WIDTH - 40, y), 1)
    pygame.draw.circle(screen, color, (SCREEN_WIDTH // 2, y), 4)


# ─── Кнопки для різних екранів ─────────────────────────────
btn_start   = Button(200, 390, 200, 44, "ПОЧАТИ ГРУ")
btn_ua      = Button(130, 340, 150, 44, "УКРАЇНСЬКА")
btn_en      = Button(320, 340, 150, 44, "ENGLISH")
btn_name_ok = Button(200, 430, 200, 44, "ПІДТВЕРДИТИ")
btn_self     = Button(70, 500, 200, 48, "ГОДУЮ СЕБЕ")
btn_dealer   = Button(330, 500, 200, 48, "ГОДУЮ КР'ЄЄ")
btn_show     = Button(220, 560, 160, 36, "Показати барабан")
btn_menu     = Button(200, 580, 200, 44, "ГОЛОВНЕ МЕНЮ")
btn_restart  = Button(200, 640, 200, 44, "НОВА ГРА")

name_box = InputBox(150, 370, 300, 42)

clock = pygame.time.Clock()


def reset_game():
    global state, player_name, ammo, message_log, result_msg, pending_enemy, show_ammo
    state = STATE_MENU
    player_name = ""
    ammo = []
    message_log = []
    result_msg = ""
    pending_enemy = False
    show_ammo = False
    name_box.text = ""
    name_box.active = False


def player_action(feed_self: bool):
    """Повертає (живий:bool, повідомлення:str, колір)"""
    if not ammo:
        return None, "Шаурма закінчилась! Нічия!", WHITE_COLOR
    shot = ammo.pop(0)
    if feed_self:
        if shot == 0:
            return True, "Шматочок безпечний — ти ЖИВИЙ! 😌", SAFE_COLOR
        else:
            return False, "Отрута! ТИ МЕРТВИЙ ☠", RED_COLOR
    else:
        if shot == 0:
            return True, "Круп'є вижив... 😤 (шматочок чистий)", GOLD_COLOR
        else:
            return False, "Круп'є ОТРУЇВСЯ! Ти ПЕРЕМІГ! 🏆", GOLD_COLOR


def enemy_action():
    
    if not ammo:
        return None, "Шаурма закінчилась! Нічия!", WHITE_COLOR
    v = random.randint(0, 1)
    shot = ammo.pop(0)
    if v == 0:
        if shot == 0:
            return True, "Круп'є годує СЕБЕ... і виживає 😤", WHITE_COLOR
        else:
            return False, "Круп'є з'їв отруту сам... ПЕРЕМОГА! 🏆", GOLD_COLOR
    else:
        if shot == 0:
            return True, "Круп'є годує ТЕБЕ — і ти виживаєш 😅", WHITE_COLOR
        else:
            return False, "Круп'є годує ТЕБЕ... ОТРУТА! ТИ МЕРТВИЙ ☠", RED_COLOR



running = True
cursor_blink = 0

while running:
    dt = clock.tick(30)
    cursor_blink += dt
    cursor_on = (cursor_blink % 1000) < 500

    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    screen.fill(BG_COLOR)


    if state == STATE_MENU:
        draw_shaurma(SCREEN_WIDTH // 2, 210, scale=0.85)

        draw_centered("АРАБСЬКА РУЛЕТКА", font_title, GOLD_COLOR, 35)
        draw_ornament_line(72)

        for event in events:
            if btn_start.clicked(event):
                state = STATE_LANG

        btn_start.draw(screen)
        lbl = font_footer.render("зроблено студією MR SWEETS", True, DARK_GOLD)
        screen.blit(lbl, (SCREEN_WIDTH // 2 - lbl.get_width() // 2, SCREEN_HEIGHT - 30))


    elif state == STATE_LANG:
        draw_centered("АРАБСЬКА РУЛЕТКА", font_title, GOLD_COLOR, 35)
        draw_ornament_line(72)
        draw_centered("Виберіть мову / Choose language", font_mid, WHITE_COLOR, 260)

        for event in events:
            if btn_ua.clicked(event):
                state = STATE_NAME
            if btn_en.clicked(event):
                add_log("Ми тут таких не любим!", RED_COLOR)
                state = STATE_NAME

        btn_ua.draw(screen)
        btn_en.draw(screen)
        draw_shaurma(SCREEN_WIDTH // 2, 200, scale=0.75)

    elif state == STATE_NAME:
        draw_centered("АРАБСЬКА РУЛЕТКА", font_title, GOLD_COLOR, 35)
        draw_ornament_line(72)
        draw_centered("Підпишіть договір — введіть своє ім'я:", font_mid, WHITE_COLOR, 310)

        name_box.draw(screen, cursor_on)

        for event in events:
            entered = name_box.handle(event)
            if btn_name_ok.clicked(event) or entered:
                name = name_box.text.strip()
                if name.lower() == "сталін":
                    state = STATE_GAMEOVER
                    result_msg = "Ти кривавий диктатор, але в тебе шикарні вуса\nВАС ВБИЛИ"
                elif name:
                    player_name = name
                    ammor()
                    message_log = [
                        (f"{player_name}, ДЯКУЮ ЩО ПІДПИСАЛИ ДОГОВІР", GOLD_COLOR),
                        ("В кожному шматочку шаурми може бути отрута!", WHITE_COLOR),
                        ("Барабан заряджено. Удачі... 🎲", SAFE_COLOR),
                    ]
                    state = STATE_MAIN

        btn_name_ok.draw(screen)
        draw_shaurma(SCREEN_WIDTH // 2, 190, scale=0.7)


    elif state == STATE_MAIN:

        draw_shaurma(130, 260, scale=0.65)


        if show_ammo:
            draw_drum(450, 260)
        else:
            pygame.draw.circle(screen, PANEL_COLOR, (450, 260), 68)
            pygame.draw.circle(screen, BTN_BORDER, (450, 260), 68, 2)
            q = font_small.render("?  ?  ?", True, GRAY_COLOR)
            screen.blit(q, (450 - q.get_width() // 2, 260 - q.get_height() // 2))


        draw_centered("АРАБСЬКА РУЛЕТКА", font_title, GOLD_COLOR, 18)
        draw_ornament_line(54)


        name_lbl = font_mid.render(f"Гравець: {player_name}", True, WHITE_COLOR)
        screen.blit(name_lbl, (20, 58))
        ammo_lbl = font_mid.render(f"Шматочків: {len(ammo)}", True, GOLD_COLOR)
        screen.blit(ammo_lbl, (SCREEN_WIDTH - ammo_lbl.get_width() - 20, 58))

        draw_ornament_line(84)


        log_y = 90
        log_bg = pygame.Rect(20, log_y - 5, SCREEN_WIDTH - 40, 105)
        pygame.draw.rect(screen, PANEL_COLOR, log_bg, border_radius=6)
        pygame.draw.rect(screen, DARK_GOLD, log_bg, 1, border_radius=6)
        for i, (msg, col) in enumerate(message_log[-5:]):
            lbl = font_small.render(msg, True, col)
            screen.blit(lbl, (30, log_y + i * 19))


        turn_lbl = font_big.render("ВАШ ХІД — Кого годуємо?", True, GOLD_COLOR)
        screen.blit(turn_lbl, (SCREEN_WIDTH // 2 - turn_lbl.get_width() // 2, 460))


        if not ammo:
            add_log("Шаурма закінчилась! Нічия!", WHITE_COLOR)
            state = STATE_GAMEOVER
            result_msg = "Шаурма закінчилась!\nНІЧИЯ — обидва живі!"
        else:
            for event in events:
                if btn_self.clicked(event):
                    alive, msg, col = player_action(True)
                    add_log(msg, col)
                    if alive is False:
                        state = STATE_GAMEOVER
                        result_msg = msg
                    elif alive is True:
                        if ammo:
                            alive_e, msg_e, col_e = enemy_action()
                            add_log(msg_e, col_e)
                            if alive_e is False and col_e == GOLD_COLOR:
                                state = STATE_WIN
                                result_msg = msg_e
                            elif alive_e is False:
                                state = STATE_GAMEOVER
                                result_msg = msg_e

                if btn_dealer.clicked(event):
                    alive, msg, col = player_action(False)
                    add_log(msg, col)
                    if alive is False and col == GOLD_COLOR:
                        state = STATE_WIN
                        result_msg = msg
                    elif alive is True:
                        if ammo:
                            alive_e, msg_e, col_e = enemy_action()
                            add_log(msg_e, col_e)
                            if alive_e is False and col_e == GOLD_COLOR:
                                state = STATE_WIN
                                result_msg = msg_e
                            elif alive_e is False:
                                state = STATE_GAMEOVER
                                result_msg = msg_e

                if btn_show.clicked(event):
                    show_ammo = not show_ammo

            btn_self.draw(screen)
            btn_dealer.draw(screen)
            btn_show.draw(screen)


        pygame.draw.circle(screen, POISON_COLOR, (240, 625), 8)
        leg1 = font_small.render("— отрута", True, WHITE_COLOR)
        screen.blit(leg1, (254, 618))
        pygame.draw.circle(screen, GRAY_COLOR, (330, 625), 8)
        leg2 = font_small.render("— безпечний", True, WHITE_COLOR)
        screen.blit(leg2, (344, 618))


    elif state == STATE_GAMEOVER:
        draw_shaurma(SCREEN_WIDTH // 2, 230, scale=0.9)
        draw_centered("АРАБСЬКА РУЛЕТКА", font_title, GOLD_COLOR, 30)
        draw_ornament_line(68)
        draw_centered("ГРАВЕЦЬ ВИБУВ", font_big, RED_COLOR, 440)
        lines = result_msg.split("\n")
        for i, line in enumerate(lines):
            draw_centered(line, font_mid, WHITE_COLOR, 470 + i * 26)

        for event in events:
            if btn_restart.clicked(event):
                reset_game()
                state = STATE_MENU
            if btn_menu.clicked(event):
                reset_game()

        btn_restart.draw(screen)
        btn_menu.draw(screen)


    elif state == STATE_WIN:
        draw_shaurma(SCREEN_WIDTH // 2, 230, scale=0.9)
        draw_centered("АРАБСЬКА РУЛЕТКА", font_title, GOLD_COLOR, 30)
        draw_ornament_line(68)
        draw_centered("ПЕРЕМОГА! 🏆", font_big, GOLD_COLOR, 440)
        lines = result_msg.split("\n")
        for i, line in enumerate(lines):
            draw_centered(line, font_mid, WHITE_COLOR, 470 + i * 26)

        for event in events:
            if btn_restart.clicked(event):
                reset_game()
                state = STATE_MENU
            if btn_menu.clicked(event):
                reset_game()

        btn_restart.draw(screen)
        btn_menu.draw(screen)

    pygame.display.flip()

pygame.quit()
sys.exit()
