"""Giao dien Pygame hien thi va chuyen thao tac choi toi GameController.

Khoi chay tu thu muc goc cua du an bang lenh ``python main.py``.
Giao dien khong tu tao ban co, xet luat thang hoac chon nuoc di cho AI;
nhung trach nhiem do thuoc ve controller, game va ai.
"""
import io
import math
import random
import struct
import wave
from concurrent.futures import Future, ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import pygame

from game import EMPTY, PLAYER_AI, PLAYER_HUMAN, DEFAULT_WIN_LENGTH
from game.puzzles import PuzzleSession, get_puzzle, get_next_puzzle, TOTAL_PUZZLES

# Controller va AI luu quan bang so; giao dien chi doi sang ky hieu de ve
SYMBOLS = {EMPTY: "", PLAYER_HUMAN: "X", PLAYER_AI: "O"}


# ===== MAU SAC, FONT VA HINH NEN =====
WIDTH, HEIGHT = 1100, 720  # kich thuoc thiet ke; moi toa do ben duoi tinh theo he nay
HERE = Path(__file__).resolve().parent

CREAM = (250, 240, 214)
DARK = (46, 30, 16)
WOOD = (205, 160, 104)
WOOD_DARK = (112, 74, 42)
BARK = (84, 55, 34)
GREEN = (74, 124, 52)
GREEN_LIGHT = (126, 240, 110)


@lru_cache(maxsize=128)
def font(size, bold=False):
    # Uu tien font pho bien tren Windows va Linux
    return pygame.font.SysFont("segoeui,arial,dejavusans", size, bold=bold)


def text(surface, content, size, center, color=CREAM, bold=False, shadow=True):
    f = font(size, bold)
    if shadow:
        s = f.render(content, True, (20, 28, 12))
        surface.blit(s, s.get_rect(center=(center[0] + 2, center[1] + 3)))
    img = f.render(content, True, color)
    surface.blit(img, img.get_rect(center=center))


def _leaf(surface, rng, x, y, size, color):
    leaf = pygame.Surface((size * 2, size), pygame.SRCALPHA)
    pygame.draw.ellipse(leaf, color, leaf.get_rect())
    pygame.draw.line(leaf, (30, 60, 24), (0, size // 2), (size * 2, size // 2), 1)
    leaf = pygame.transform.rotate(leaf, rng.uniform(0, 360))
    surface.blit(leaf, leaf.get_rect(center=(x, y)))


@lru_cache(maxsize=1)
def base_background():
    """Dung background.png/jpg canh file nay neu co, khong thi tu ve khu rung (1100x720)."""
    for name in ("background.png", "background.jpg"):
        path = HERE / name
        if path.exists():
            image = pygame.image.load(str(path)).convert()
            return pygame.transform.smoothscale(image, (WIDTH, HEIGHT))

    rng = random.Random(7)
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):  # troi sang o tren, dat toi o duoi
        t = y / HEIGHT
        color = [int(a + (b - a) * t) for a, b in zip((176, 204, 128), (28, 55, 28))]
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))
    for _ in range(26):  # than cay phia xa
        x, w = rng.randrange(WIDTH), rng.randrange(14, 46)
        trunk = pygame.Surface((w, HEIGHT), pygame.SRCALPHA)
        trunk.fill((52, 66, 34, rng.randrange(60, 150)))
        bg.blit(trunk, (x, 0))
    small = pygame.transform.smoothscale(bg, (WIDTH // 8, HEIGHT // 8))  # lam mo
    bg = pygame.transform.smoothscale(small, (WIDTH, HEIGHT))
    greens = [(46, 92, 36), (70, 122, 44), (104, 152, 54), (36, 74, 34)]
    for _ in range(1100):  # la vien quanh khung hinh
        side = rng.choice("TBBLR")
        if side == "T":
            x, y = rng.randrange(WIDTH), abs(rng.gauss(0, 32))
        elif side == "B":
            x, y = rng.randrange(WIDTH), HEIGHT - abs(rng.gauss(0, 38))
        else:
            x = abs(rng.gauss(0, 34))
            x = x if side == "L" else WIDTH - x
            y = rng.randrange(HEIGHT)
        _leaf(bg, rng, x, y, rng.randrange(10, 24), rng.choice(greens))
    for _ in range(70):  # hoa nho
        x = rng.choice([rng.randrange(0, 150), rng.randrange(WIDTH - 150, WIDTH)])
        y = rng.randrange(HEIGHT - 170, HEIGHT)
        pygame.draw.circle(bg, rng.choice([(130, 140, 232), (240, 240, 232)]), (x, y), 4)
        pygame.draw.circle(bg, (250, 215, 90), (x, y), 1)
    return bg


_bg_cache = {}


def background(w, h):
    """Phong nen phu kin cua so (cover), giu ti le. Chi tinh lai khi doi kich thuoc."""
    if _bg_cache.get("size") != (w, h):
        base = base_background()
        k = max(w / WIDTH, h / HEIGHT)
        scaled = pygame.transform.smoothscale(base, (int(WIDTH * k) + 1, int(HEIGHT * k) + 1))
        bg = pygame.Surface((w, h))
        bg.blit(scaled, scaled.get_rect(center=(w // 2, h // 2)))
        _bg_cache["size"] = (w, h)
        _bg_cache["img"] = bg
    return _bg_cache["img"]


def panel(surface, rect, color=(60, 40, 24), alpha=215, radius=22):
    layer = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(layer, (*color, alpha), layer.get_rect(), border_radius=radius)
    pygame.draw.rect(layer, (*WOOD, 255), layer.get_rect(), 3, border_radius=radius)
    surface.blit(layer, rect)


# ===== AM THANH NEN =====
def make_ambience():
    """Tao tieng chim hot va la xao xac ngay trong bo nho."""
    RATE, SECONDS = 44100, 16
    rng = random.Random(11)
    total = RATE * SECONDS
    data = [0.0] * total

    low = slow = 0.0
    for i in range(total):  # la xao xac: nhieu da loc, to nho theo con gio
        noise = rng.uniform(-1, 1)
        low += 0.45 * (noise - low)
        slow += 0.05 * (noise - slow)
        t = i / total
        gust = 0.55 + 0.3 * math.sin(2 * math.pi * 3 * t) + 0.15 * math.sin(2 * math.pi * 7 * t)
        data[i] = (low - slow) * 0.16 * gust
        if rng.random() < 0.0007 * gust:  # tieng la cham nhau
            for k in range(300):
                data[(i + k) % total] += rng.uniform(-1, 1) * 0.07 * math.exp(-k / 70)

    when = 0.8
    while when < SECONDS - 1.5:  # chim hot tung dot
        base, volume = rng.uniform(2400, 4200), rng.uniform(0.08, 0.2)
        for note in range(rng.randint(2, 5)):
            start = int((when + note * 0.16) * RATE)
            length = int(rng.uniform(0.06, 0.12) * RATE)
            sweep, phase = rng.uniform(-900, 1400), 0.0
            for k in range(length):
                p = k / length
                phase += 2 * math.pi * (base + sweep * p) / RATE
                data[start + k] += math.sin(phase) * math.sin(math.pi * p) ** 2 * volume
        when += rng.uniform(1.4, 3.0)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32767)) for v in data))
    buffer.seek(0)
    return buffer


# ===== HIEU UNG: PHAO HOA, MUA, MAY, ROBOT =====
def draw_fireworks(surface, ms, w, h):
    u = min(w / WIDTH, h / HEIGHT)
    colors = [(255, 214, 80), (255, 110, 130), (110, 220, 255), (150, 255, 130), (220, 150, 255)]
    layer = pygame.Surface((w, h), pygame.SRCALPHA)
    for slot in range(5):  # 5 chum phao no lech nhip nhau
        shifted = ms + slot * 320
        round_no, age = shifted // 1600, (shifted % 1600) / 1600
        rng = random.Random(round_no * 10 + slot)
        x = rng.choice([rng.randint(int(w * 0.06), int(w * 0.31)),
                        rng.randint(int(w * 0.69), int(w * 0.94))])
        y = rng.randint(int(h * 0.12), int(h * 0.64))
        color = rng.choice(colors)
        spread = 150 * u * (1 - (1 - age) ** 3)
        alpha = int(255 * (1 - age))
        for i in range(36):
            angle = 2 * math.pi * i / 36
            reach = spread * (1 if i % 2 else 0.65)
            px = x + math.cos(angle) * reach
            py = y + math.sin(angle) * reach + 60 * u * age * age  # roi dan xuong
            tail = (x + (px - x) * 0.82, y + (py - y) * 0.82)
            pygame.draw.line(layer, (*color, alpha // 2), tail, (px, py), max(1, int(2 * u)))
            pygame.draw.circle(layer, (*color, alpha), (px, py), max(2, int(3 * u)))
    surface.blit(layer, (0, 0))


def draw_rain(surface, ms, w, h):
    u = min(w / WIDTH, h / HEIGHT)
    rng = random.Random(5)
    for _ in range(int(130 * w * h / (WIDTH * HEIGHT))):  # cua so lon thi nhieu hat mua hon
        x = rng.randrange(w + 100)
        speed = rng.uniform(0.35, 0.65)
        y = (rng.randrange(h) + ms * speed * u) % h
        pygame.draw.line(surface, (150, 185, 225), (x, y), (x - 5 * u, y + 18 * u), max(1, int(2 * u)))


def draw_cloud(surface, center):
    x, y = center
    color = (150, 160, 175)
    for dx, dy, r in ((-42, 8, 26), (-10, -8, 36), (28, 0, 30), (50, 12, 20)):
        pygame.draw.circle(surface, color, (x + dx, y + dy), r)
    pygame.draw.rect(surface, color, (x - 44, y + 8, 96, 26))
    for dx in (-16, 20):  # mat buon
        pygame.draw.circle(surface, DARK, (x + dx, y + 6), 5)
    pygame.draw.arc(surface, DARK, (x - 14, y + 19, 32, 20), 0.3, math.pi - 0.3, 3)


def draw_robot(surface, center, ms):
    x, y = center
    metal, edge = (176, 196, 204), (70, 90, 100)
    pygame.draw.line(surface, edge, (x, y - 36), (x, y - 52), 4)
    glow = GREEN_LIGHT if (ms // 300) % 2 else (255, 214, 80)  # den nhap nhay
    pygame.draw.circle(surface, glow, (x, y - 55), 7)
    for side in (-52, 42):  # tai
        pygame.draw.rect(surface, edge, (x + side, y - 12, 10, 26), border_radius=4)
    head = pygame.Rect(x - 44, y - 38, 88, 72)
    pygame.draw.rect(surface, metal, head, border_radius=18)
    pygame.draw.rect(surface, edge, head, 4, border_radius=18)
    look = int(math.sin(ms / 350) * 5)  # mat dao qua lai
    for dx in (-19, 19):
        pygame.draw.circle(surface, (30, 45, 55), (x + dx, y - 10), 12)
        pygame.draw.circle(surface, GREEN_LIGHT, (x + dx + look, y - 12), 5)
    pygame.draw.line(surface, edge, (x - 16, y + 17), (x + 16, y + 17), 4)
    for i in range(3):  # bong bong suy nghi
        lift = max(0, math.sin(ms / 180 - i * 1.1)) * 7
        pygame.draw.circle(surface, CREAM, (x + 58 + i * 16, int(y - 34 - i * 10 - lift)), 4 + i * 2)


def draw_sprite(surface, fn, center, u, box, *args):
    """Ve sprite (robot, may) len surface nho box x box, roi phong theo u va dan vao center."""
    small = pygame.Surface((box, box), pygame.SRCALPHA)
    fn(small, (box // 2, box // 2), *args)
    size = max(1, int(box * u))
    big = pygame.transform.smoothscale(small, (size, size))
    surface.blit(big, big.get_rect(center=center))


# ===== NUT BAM =====
class Button:
    def __init__(self, label, center, size, action, selected=lambda: False, font_size=22):
        self.label = label
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = center
        self.action = action
        self.selected = selected
        self.font_size = font_size

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.action()
                return True
        return False

    def draw(self, surface):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        rect = self.rect.move(0, -2 if hover else 0)
        if self.selected():
            fill = GREEN
        else:
            fill = (156, 108, 64) if hover else WOOD_DARK
        pygame.draw.rect(surface, (35, 24, 14), self.rect.move(0, 5), border_radius=16)
        pygame.draw.rect(surface, fill, rect, border_radius=16)
        border = GREEN_LIGHT if self.selected() else WOOD
        pygame.draw.rect(surface, border, rect, 3, border_radius=16)
        text(surface, self.label, self.font_size, rect.center, bold=True)


# ===== BAN CO =====
class BoardView:
    def __init__(self, size, center, u=1.0, max_side=560):
        self.size = size
        self.u = u
        # o tu co theo co ban va theo he so phong u
        self.cell = max(4, min(int(max_side * u) // size, int(120 * u)))
        side = self.cell * size
        self.rect = pygame.Rect(0, 0, side, side)
        self.rect.center = center
        pad = int(22 * u)
        self.wood = self._make_wood(self.rect.inflate(2 * pad, 2 * pad).size)

    def _make_wood(self, size):
        u = self.u
        radius = max(6, int(34 * u))
        rng = random.Random(3)
        wood = pygame.Surface(size, pygame.SRCALPHA)
        wood.fill(WOOD)
        cx, cy = size[0] // 2, size[1] // 2
        for r in range(max(4, int(12 * u)), size[0], max(4, int(17 * u))):  # van go
            pygame.draw.circle(wood, (188, 140, 88), (cx + rng.randint(-3, 3), cy), r, max(1, int(2 * u)))
        mask = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255), mask.get_rect(), border_radius=radius)
        wood.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        pygame.draw.rect(wood, BARK, wood.get_rect(), max(2, int(9 * u)), border_radius=radius)
        return wood

    def cell_at(self, pos):
        if not self.rect.collidepoint(pos):
            return None
        return ((pos[1] - self.rect.y) // self.cell, (pos[0] - self.rect.x) // self.cell)

    def cell_rect(self, row, col):
        return pygame.Rect(self.rect.x + col * self.cell, self.rect.y + row * self.cell,
                           self.cell, self.cell)

    def draw(self, surface, grid, hover=None):
        u = self.u
        line_w = max(1, int(2 * u))
        outer = self.wood.get_rect(center=self.rect.center)
        pygame.draw.rect(surface, (25, 35, 15), outer.move(0, int(10 * u)),
                         border_radius=max(6, int(34 * u)))
        surface.blit(self.wood, outer)
        if hover:
            pygame.draw.rect(surface, (236, 205, 148), self.cell_rect(*hover))
        for i in range(self.size + 1):
            offset = i * self.cell
            x, y = self.rect.x + offset, self.rect.y + offset
            pygame.draw.line(surface, WOOD_DARK, (x, self.rect.top), (x, self.rect.bottom), line_w)
            pygame.draw.line(surface, WOOD_DARK, (self.rect.left, y), (self.rect.right, y), line_w)
        for row in range(self.size):
            for col in range(self.size):
                if grid[row][col]:
                    draw_piece(surface, grid[row][col], self.cell_rect(row, col).center,
                               int(self.cell * 0.41))


def draw_piece(surface, mark, center, r):
    """X la vien soi nau, O la vien reu phat sang."""
    x, y = center
    pygame.draw.circle(surface, (74, 50, 30), (x + 1, y + 3), r)
    width = max(3, r // 5)
    if mark == "X":
        pygame.draw.circle(surface, (126, 86, 54), center, r)
        d = int(r * 0.45)
        pygame.draw.line(surface, CREAM, (x - d, y - d), (x + d, y + d), width)
        pygame.draw.line(surface, CREAM, (x + d, y - d), (x - d, y + d), width)
    else:
        pygame.draw.circle(surface, (52, 108, 32), center, r)
        pygame.draw.circle(surface, GREEN_LIGHT, center, int(r * 0.58), width)


# ===== CAC MAN HINH =====
CX = WIDTH // 2


class Screen:
    def __init__(self, app):
        self.app = app
        self.layout(app.w, app.h)

    def layout(self, w, h):
        """Tinh lai moi kich thuoc theo cua so. Goi luc khoi tao va moi khi resize."""
        self.w, self.h = w, h
        self.u = max(0.35, min(w / WIDTH, h / HEIGHT))
        self.cx, self.cy = w // 2, h // 2
        self.buttons = [Button("", (w - self.px(100), self.px(42)), self.sz(150, 42),
                               self.app.toggle_sound, font_size=self.px(16))]
        self.build()

    def build(self):
        """Lop con ghi de de tao them nut."""

    # --- Doi toa do thiet ke (1100x720) sang pixel that ---
    def px(self, v):
        return max(1, int(v * self.u))

    def sz(self, w, h):
        return (self.px(w), self.px(h))

    def P(self, x, y):
        return (int(self.cx + (x - WIDTH / 2) * self.u), int(self.cy + (y - HEIGHT / 2) * self.u))

    def R(self, x, y, w, h):
        return pygame.Rect(*self.P(x, y), self.px(w), self.px(h))

    def handle(self, event):
        for button in self.buttons:
            if button.handle(event):
                return True
        return False

    def draw(self, surface):
        surface.blit(background(self.w, self.h), (0, 0))

    def draw_buttons(self, surface):
        self.buttons[0].label = "Sound: " + ("on" if self.app.sound_on else "off")
        for button in self.buttons:
            button.draw(surface)


class IntroScreen(Screen):
    def build(self):
        self.buttons.append(Button("START", self.P(CX - 160, 560), self.sz(280, 76),
                                   lambda: self.app.go("settings"), font_size=self.px(30)))
        self.buttons.append(Button("PUZZLES", self.P(CX + 160, 560), self.sz(280, 76),
                                   lambda: self.app.go("puzzle_menu"), font_size=self.px(30)))

    def draw(self, surface):
        super().draw(surface)
        P, px = self.P, self.px
        panel(surface, self.R(CX - 330, 105, 660, 370), alpha=185)
        text(surface, "GREEN FOREST CARO", px(52), P(CX, 180), bold=True)
        text(surface, "Place your pieces among the birds and leaves", px(22), P(CX, 240))
        bob = math.sin(pygame.time.get_ticks() / 500) * 8  # quan co nhap nho
        draw_piece(surface, "X", P(CX - 80, 360 + bob), px(58))
        draw_piece(surface, "O", P(CX + 80, 360 - bob), px(58))
        self.draw_buttons(surface)


class SettingsScreen(Screen):
    def build(self):
        s = self.app.settings
        fs = self.px(22)
        for x, key, label in ((CX - 135, "pvp", "Player vs Player"), (CX + 135, "pvc", "Player vs Computer")):
            self.buttons.append(Button(label, self.P(x, 265), self.sz(250, 70),
                                       lambda k=key: s.update(mode=k),
                                       lambda k=key: s["mode"] == k, font_size=fs))
        for x, n in ((CX - 180, 3), (CX, 10), (CX + 180, 15)):
            self.buttons.append(Button(f"{n} x {n}", self.P(x, 420), self.sz(150, 70),
                                       lambda v=n: s.update(size=v),
                                       lambda v=n: s["size"] == v, font_size=fs))
        self.buttons.append(Button("Back", self.P(CX - 130, 560), self.sz(220, 64),
                                   lambda: self.app.go("intro"), font_size=fs))
        self.buttons.append(Button("Play", self.P(CX + 130, 560), self.sz(220, 64),
                                   self.app.start_game, font_size=fs))

    def draw(self, surface):
        super().draw(surface)
        P, px = self.P, self.px
        panel(surface, self.R(CX - 330, 90, 660, 530))
        text(surface, "SETTINGS", px(40), P(CX, 145), bold=True)
        text(surface, "Game mode", px(22), P(CX, 205))
        text(surface, "Board size", px(22), P(CX, 360))
        self.draw_buttons(surface)


class PlayScreen(Screen):
    def __init__(self, app):
        # du lieu phai tao truoc super().__init__ vi layout() se goi build()
        self.controller = app.controller
        self.size = self.controller.board_size
        self.win_length = self.controller.win_length
        self.thinking = False
        self.ai_future: Future | None = None
        self.result = None
        self.result_started = 0
        self.popup_buttons = []
        super().__init__(app)

    def build(self):
        # ban co va nut duoc tao lai moi lan resize; du lieu van nam o controller
        self.view = BoardView(self.size, self.P(390, HEIGHT // 2), self.u)
        fs = self.px(22)
        x = 900
        self.buttons.append(Button("Restart", self.P(x, 430), self.sz(220, 58), self.reset, font_size=fs))
        self.buttons.append(Button("Settings", self.P(x, 510), self.sz(220, 58),
                                   lambda: self.app.go("settings"), font_size=fs))
        self.buttons.append(Button("Main menu", self.P(x, 590), self.sz(220, 58),
                                   lambda: self.app.go("intro"), font_size=fs))
        if self.result:  # dang mo popup thi tao lai nut popup theo kich thuoc moi
            self.make_popup_buttons()

    def reset(self):
        # Controller la chu so huu cua ban co; UI chi xoa trang thai trinh bay
        self.controller.restart_game()
        self.thinking = False
        self.ai_future = None
        self.result = None
        self.result_started = 0
        self.popup_buttons = []

    def set_thinking(self, value):
        """Danh dau giao dien dang cho controller xu ly luot cua AI."""
        self.thinking = value

    def make_popup_buttons(self):
        fs = self.px(22)
        self.popup_buttons = [
            Button("Restart", self.P(CX - 105, 495), self.sz(180, 56), self.reset, font_size=fs),
            Button("Main menu", self.P(CX + 105, 495), self.sz(180, 56),
                   lambda: self.app.go("intro"), font_size=fs),
        ]

    def show_result(self, winner):
        """winner la "X", "O" hoac "draw". Che do vs May: nguoi choi la X."""
        self.thinking = False
        self.result = winner
        self.result_started = pygame.time.get_ticks()
        self.make_popup_buttons()

    def handle(self, event):
        self._sync_result()
        if self.result:
            # popup dang mo: chi nut am thanh va nut popup nhan thao tac
            for button in self.buttons[:1] + self.popup_buttons:
                if button.handle(event):
                    break
            return
        if self.thinking:
            # AI dang chay: chi cho doi am thanh, khoa cac nut khac
            self.buttons[0].handle(event)
            return
        if super().handle(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            cell = self.view.cell_at(event.pos)
            if cell is not None:
                self.on_cell_click(*cell)

    def on_cell_click(self, row, col):
        self.play_move(row, col)

    def play_move(self, row, col):
        """Chuyen nuoc di cho controller va cap nhat hieu ung theo ket qua."""
        if self.result or self.thinking:
            return
        if self.controller.mode == "pvc":
            # chay tren luong nen de cua so khong bi dung khi AI tinh toan
            self.set_thinking(True)
            self.ai_future = self.app.ai_executor.submit(
                self.controller.handle_move, row, col
            )
            return
        self.controller.handle_move(row, col)
        self._sync_result()

    def update_ai(self):
        if self.ai_future is None or not self.ai_future.done():
            return
        future = self.ai_future
        try:
            future.result()  # lay ket qua o luong giao dien de loi khong bi che giau
        finally:
            self.ai_future = None
            self.set_thinking(False)
        self._sync_result()

    def _sync_result(self):
        """Doi trang thai ket thuc cua controller thanh popup ket qua (mot lan)."""
        if (self.result is not None or self.ai_future is not None
                or not self.controller.game_over):
            return
        if self.controller.is_draw:
            self.show_result("draw")
        else:
            self.show_result(SYMBOLS[self.controller.winner])

    def draw(self, surface):
        self.update_ai()
        super().draw(surface)
        P, px = self.P, self.px
        cell = self.view.cell_at(pygame.mouse.get_pos())
        if cell is not None and (self.thinking or self.result
                                 or not self.controller.board_model.is_valid_move(*cell)):
            cell = None
        grid = [[SYMBOLS[value] for value in row] for row in self.controller.board]
        self.view.draw(surface, grid, cell)
        panel(surface, self.R(765, 100, 270, 260))
        mode = "Player vs Player" if self.controller.mode == "pvp" else "Player vs Computer"
        text(surface, mode, px(22), P(900, 140), bold=True)
        text(surface, f"Board {self.size} x {self.size}, {self.win_length} in a row", px(18), P(900, 178))
        if self.thinking:
            ms = pygame.time.get_ticks()
            draw_sprite(surface, draw_robot, P(885, 270), self.u, 260, ms)
            text(surface, "Computer is thinking" + "." * (ms // 350 % 4), px(18), P(900, 332))
        else:
            text(surface, "Turn", px(20), P(900, 235))
            if not self.controller.game_over:
                draw_piece(surface, SYMBOLS[self.controller.current_player], P(900, 297), px(38))
        self.draw_buttons(surface)
        if self.result:
            self.draw_popup(surface)

    def draw_popup(self, surface):
        P, px = self.P, self.px
        ms = pygame.time.get_ticks() - self.result_started
        pvc = self.controller.mode == "pvc"
        lost = pvc and self.result == "O"
        shade = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        shade.fill((10, 18, 40, 190) if lost else (0, 0, 0, 150))
        surface.blit(shade, (0, 0))
        if lost:
            draw_rain(surface, ms, self.w, self.h)
        elif self.result != "draw":
            draw_fireworks(surface, ms, self.w, self.h)

        grow = min(1.0, 0.6 + ms / 500)  # popup phong to dan
        box = pygame.Rect(0, 0, int(px(460) * grow), int(px(380) * grow))
        box.center = (self.cx, self.cy)
        panel(surface, box, (46, 54, 72) if lost else (60, 40, 24), alpha=245)
        if grow < 1:
            return

        if self.result == "draw":
            title, note = "DRAW!", "Both sides are evenly matched"
            draw_piece(surface, "X", P(CX - 55, 270), px(42))
            draw_piece(surface, "O", P(CX + 55, 270), px(42))
        elif lost:
            title, note = "YOU LOST", "The computer won this game. Try again!"
            draw_sprite(surface, draw_cloud, P(CX, 255), self.u, 200)
        else:
            title = "VICTORY!" if pvc else f"{self.result} WINS!"
            note = "You beat the computer" if pvc else "Congratulations to the winner"
            draw_piece(surface, self.result, P(CX, 262 + math.sin(ms / 250) * 7), px(52))
        text(surface, title, px(40), P(CX, 368), bold=True)
        text(surface, note, px(19), P(CX, 420))
        for button in self.popup_buttons:
            button.draw(surface)


class PuzzleMenuScreen(Screen):
    def build(self):
        fs = self.px(20)
        for i in range(TOTAL_PUZZLES):  # luoi 8 cot x 5 hang
            row, col = divmod(i, 8)
            self.buttons.append(Button(str(i + 1), self.P(CX - 273 + col * 78, 230 + row * 68),
                                       self.sz(66, 56), lambda n=i + 1: self.open_level(n),
                                       font_size=fs))
        self.buttons.append(Button("Back", self.P(CX, 575), self.sz(220, 60),
                                   lambda: self.app.go("intro"), font_size=self.px(22)))

    def open_level(self, n):
        self.app.puzzle_id = n
        self.app.go("puzzle")

    def draw(self, surface):
        super().draw(surface)
        P, px = self.P, self.px
        panel(surface, self.R(CX - 330, 90, 660, 530))
        text(surface, "PUZZLES", px(40), P(CX, 145), bold=True)
        text(surface, "Choose a level", px(22), P(CX, 190))
        self.draw_buttons(surface)


class PuzzleScreen(Screen):
    def __init__(self, app):
        # du lieu phai tao truoc super().__init__ vi layout() se goi build()
        self.puzzle = get_puzzle(app.puzzle_id)
        self.session = PuzzleSession(self.puzzle)
        self.size = self.puzzle.board_size
        self.hint = None
        self.message = ""
        super().__init__(app)

    def build(self):
        self.view = BoardView(self.size, self.P(390, HEIGHT // 2), self.u)
        fs = self.px(22)
        x, w, h = 900, 220, 50
        self.buttons.append(Button("Hint", self.P(x, 395), self.sz(w, h), self.on_hint, font_size=fs))
        self.buttons.append(Button("Undo", self.P(x, 455), self.sz(w, h), self.on_undo, font_size=fs))
        self.buttons.append(Button("Restart", self.P(x, 515), self.sz(w, h), self.on_restart, font_size=fs))
        # nut Next sang xanh khi da giai xong man
        self.buttons.append(Button("Next level", self.P(x, 575), self.sz(w, h), self.on_next,
                                   lambda: self.session.status == "solved", font_size=fs))
        self.buttons.append(Button("Levels", self.P(x, 635), self.sz(w, h),
                                   lambda: self.app.go("puzzle_menu"), font_size=fs))

    def on_hint(self):
        if self.session.status == "playing":
            self.hint = self.session.get_hint()

    def on_undo(self):
        self.session.undo()
        self.hint = None
        self.message = ""

    def on_restart(self):
        self.session.reset()
        self.hint = None
        self.message = ""

    def on_next(self):
        if self.session.status != "solved":
            return
        nxt = get_next_puzzle(self.puzzle.id)
        if nxt is None:
            self.message = "All levels done!"
            return
        self.app.puzzle_id = nxt.id
        self.app.go("puzzle")

    def handle(self, event):
        if super().handle(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            cell = self.view.cell_at(event.pos)
            if cell:
                self.on_cell_click(*cell)

    def on_cell_click(self, row, col):
        if self.session.status != "playing":
            return
        result = self.session.make_move(row, col)
        if not result["accepted"]:
            return
        self.hint = None
        status = self.session.status
        if status == "solved":
            self.message = "Level solved!"
        elif status == "failed":
            self.message = "Wrong move!"
        else:
            self.message = "Correct, keep going"

    def mark(self, surface, cell, color):
        """Ve vong tron quanh mot o (goi y va chuoi thang)."""
        rect = self.view.cell_rect(*cell)
        pygame.draw.circle(surface, color, rect.center, int(self.view.cell * 0.47), max(2, self.px(3)))

    def draw(self, surface):
        super().draw(surface)
        P, px = self.P, self.px
        playing = self.session.status == "playing"
        board = self.session.board_model
        hover = self.view.cell_at(pygame.mouse.get_pos())
        if hover and (not playing or not board.is_valid_move(*hover)):
            hover = None
        grid = [[SYMBOLS[v] for v in row] for row in board.grid]
        self.view.draw(surface, grid, hover)
        if self.hint:
            self.mark(surface, self.hint, (255, 214, 80))
        for cell in self.session.winning_cells:
            self.mark(surface, cell, GREEN_LIGHT)

        panel(surface, self.R(765, 100, 270, 260))
        text(surface, f"Level {self.puzzle.id} / {TOTAL_PUZZLES}", px(24), P(900, 140), bold=True)
        text(surface, self.puzzle.difficulty.capitalize(), px(20), P(900, 180))
        text(surface, f"Your moves left: {self.session.player_moves_remaining}", px(18), P(900, 220))
        text(surface, "You play X", px(18), P(900, 255))
        color = (255, 130, 120) if self.session.status == "failed" else GREEN_LIGHT
        text(surface, self.message, px(20), P(900, 310), color=color, bold=True)
        self.draw_buttons(surface)


# ===== KHOI TAO VA VAN HANH UNG DUNG =====
class CaroApp:
    def __init__(self, controller):
        self.controller = controller
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Green Forest Caro")
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.w, self.h = WIDTH, HEIGHT  # kich thuoc cua so hien tai
        self.clock = pygame.time.Clock()
        self.settings = {"mode": "pvp", "size": controller.board_size}
        self.ai_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="caro-ai")
        self.sound_on = True
        self.puzzle_id = 1  # man puzzle dang chon
        self.running = True
        self.start_ambience()
        self.screens = {"intro": IntroScreen, "settings": SettingsScreen, "play": PlayScreen,
                        "puzzle_menu": PuzzleMenuScreen, "puzzle": PuzzleScreen}
        self.go("intro")

    def start_ambience(self):
        try:
            pygame.mixer.music.load(make_ambience(), "wav")
            pygame.mixer.music.set_volume(0.6)
            pygame.mixer.music.play(-1)  # lap mai
        except pygame.error as error:
            print("Could not play audio:", error)

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        if self.sound_on:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()

    def start_game(self):
        """Ap dung lua chon o man cai dat vao controller truoc khi choi."""
        size = self.settings["size"]
        win_length = min(size, DEFAULT_WIN_LENGTH)
        self.controller.configure_game(
            board_size=size,
            mode=self.settings["mode"],
            win_length=win_length,
        )
        self.go("play")

    def sync_size(self):
        """Moi khung hinh: so kich thuoc cua so that voi kich thuoc game dang dung."""
        ww, wh = pygame.display.get_window_size()
        if ww < 200 or wh < 200:  # dang thu nho xuong taskbar
            return
        if (ww, wh) != (self.w, self.h):
            self.window = pygame.display.set_mode((ww, wh), pygame.RESIZABLE)
            self.w, self.h = ww, wh
            self.screen.layout(ww, wh)

    def go(self, name):
        if isinstance(getattr(self, "screen", None), PlayScreen) and name != "play":
            self.controller.clear_saved_game()
        self.screen = self.screens[name](self)

    def run(self):
        try:
            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        if self.controller.confirm_exit(
                            save_current_game=isinstance(self.screen, PlayScreen)
                        ):
                            self.running = False
                    else:
                        self.screen.handle(event)
                self.sync_size()
                self.screen.draw(self.window)
                pygame.display.flip()
                self.clock.tick(60)
        finally:
            # Doi luot AI dang chay ket thuc truoc khi giai phong Pygame
            self.ai_executor.shutdown(wait=True)
            pygame.quit()