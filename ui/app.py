"""Giao diện Pygame hiển thị và chuyển thao tác chơi tới GameController.

Khởi chạy ứng dụng từ thư mục gốc của dự án bằng lệnh ``python main.py``.
Giao diện không tự tạo bàn cờ, xét luật thắng hoặc chọn nước đi cho AI;
những trách nhiệm đó thuộc về controller, game và ai.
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

# Controller và AI lưu quân bằng số; giao diện chỉ chuyển các giá trị đó
# sang ký hiệu ngắn gọn để vẽ quân cờ, không tự quản lý trạng thái ván đấu.
SYMBOLS = {EMPTY: "", PLAYER_HUMAN: "X", PLAYER_AI: "O"}


# ===== MÀU SẮC, PHÔNG CHỮ VÀ HÌNH NỀN =====
WIDTH, HEIGHT = 1100, 720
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
    # Ưu tiên các phông chữ phổ biến trên Windows và Linux để hiển thị tiếng Việt.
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
    """Dùng ảnh nền đặt cạnh tệp giao diện nếu có; nếu không, tự vẽ cảnh rừng."""
    for name in ("background.png", "background.jpg"):
        path = HERE / name
        if path.exists():
            image = pygame.image.load(str(path)).convert()
            return pygame.transform.smoothscale(image, (WIDTH, HEIGHT))

    rng = random.Random(7)
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):  # Chuyển màu dần từ bầu trời sáng phía trên xuống nền đất tối.
        t = y / HEIGHT
        color = [int(a + (b - a) * t) for a, b in zip((176, 204, 128), (28, 55, 28))]
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))
    for _ in range(26):  # Tạo những thân cây mờ ở phía xa để nền có chiều sâu.
        x, w = rng.randrange(WIDTH), rng.randrange(14, 46)
        trunk = pygame.Surface((w, HEIGHT), pygame.SRCALPHA)
        trunk.fill((52, 66, 34, rng.randrange(60, 150)))
        bg.blit(trunk, (x, 0))
    small = pygame.transform.smoothscale(bg, (WIDTH // 8, HEIGHT // 8))  # Thu nhỏ rồi phóng lại để làm mờ nền.
    bg = pygame.transform.smoothscale(small, (WIDTH, HEIGHT))
    greens = [(46, 92, 36), (70, 122, 44), (104, 152, 54), (36, 74, 34)]
    for _ in range(1100):  # Rải lá dọc mép ảnh để tạo cảm giác khung cảnh rừng.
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
    for _ in range(70):  # Thêm hoa nhỏ ở phần dưới hai bên khung hình.
        x = rng.choice([rng.randrange(0, 150), rng.randrange(WIDTH - 150, WIDTH)])
        y = rng.randrange(HEIGHT - 170, HEIGHT)
        pygame.draw.circle(bg, rng.choice([(130, 140, 232), (240, 240, 232)]), (x, y), 4)
        pygame.draw.circle(bg, (250, 215, 90), (x, y), 1)
    return bg

_bg_cache = {}


def background(w, h):
    """Phong nen phu kin cua so (cover), giu ti le, cat phan thua. Chi tinh lai khi doi kich thuoc."""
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


# ===== ÂM THANH NỀN =====
def make_ambience():
    """Tạo âm thanh chim hót và lá xào xạc trong bộ nhớ, không cần tệp âm thanh."""
    RATE, SECONDS = 44100, 16
    rng = random.Random(11)
    total = RATE * SECONDS
    data = [0.0] * total

    low = slow = 0.0
    for i in range(total):  # Tạo tiếng lá bằng nhiễu đã lọc và thay đổi âm lượng theo nhịp gió.
        noise = rng.uniform(-1, 1)
        low += 0.45 * (noise - low)
        slow += 0.05 * (noise - slow)
        t = i / total
        gust = 0.55 + 0.3 * math.sin(2 * math.pi * 3 * t) + 0.15 * math.sin(2 * math.pi * 7 * t)
        data[i] = (low - slow) * 0.16 * gust
        if rng.random() < 0.0007 * gust:  # Thỉnh thoảng thêm tiếng lá va vào nhau.
            for k in range(300):
                data[(i + k) % total] += rng.uniform(-1, 1) * 0.07 * math.exp(-k / 70)

    when = 0.8
    while when < SECONDS - 1.5:  # Phát tiếng chim thành từng đợt ngắn, cách nhau ngẫu nhiên.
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


# ===== HIỆU ỨNG TRANG TRÍ: PHÁO HOA, MƯA VÀ ROBOT =====
DEMO = False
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
    for dx in (-16, 20):  # Vẽ hai mắt rũ xuống để đám mây trông buồn bã.
        pygame.draw.circle(surface, DARK, (x + dx, y + 6), 5)
    pygame.draw.arc(surface, DARK, (x - 14, y + 19, 32, 20), 0.3, math.pi - 0.3, 3)


def draw_robot(surface, center, ms):
    x, y = center
    metal, edge = (176, 196, 204), (70, 90, 100)
    pygame.draw.line(surface, edge, (x, y - 36), (x, y - 52), 4)
    glow = GREEN_LIGHT if (ms // 300) % 2 else (255, 214, 80)  # Đổi màu đèn theo thời gian để tạo nhịp nhấp nháy.
    pygame.draw.circle(surface, glow, (x, y - 55), 7)
    for side in (-52, 42):  # Gắn hai tai ở hai bên đầu robot.
        pygame.draw.rect(surface, edge, (x + side, y - 12, 10, 26), border_radius=4)
    head = pygame.Rect(x - 44, y - 38, 88, 72)
    pygame.draw.rect(surface, metal, head, border_radius=18)
    pygame.draw.rect(surface, edge, head, 4, border_radius=18)
    look = int(math.sin(ms / 350) * 5)  # Di chuyển con ngươi nhẹ để robot có vẻ đang quan sát.
    for dx in (-19, 19):
        pygame.draw.circle(surface, (30, 45, 55), (x + dx, y - 10), 12)
        pygame.draw.circle(surface, GREEN_LIGHT, (x + dx + look, y - 12), 5)
    pygame.draw.line(surface, edge, (x - 16, y + 17), (x + 16, y + 17), 4)
    for i in range(3):  # Vẽ các bong bóng lần lượt nổi lên như robot đang suy nghĩ.
        lift = max(0, math.sin(ms / 180 - i * 1.1)) * 7
        pygame.draw.circle(surface, CREAM, (x + 58 + i * 16, int(y - 34 - i * 10 - lift)), 4 + i * 2)

def draw_sprite(surface, fn, center, u, box, *args):
    """Ve sprite (robot, may) len surface nho box x box, roi phong theo u va dan vao center."""
    small = pygame.Surface((box, box), pygame.SRCALPHA)
    fn(small, (box // 2, box // 2), *args)
    size = max(1, int(box * u))
    big = pygame.transform.smoothscale(small, (size, size))
    surface.blit(big, big.get_rect(center=center))

# ===== NÚT ĐIỀU KHIỂN =====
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


# ===== HIỂN THỊ BÀN CỜ =====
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
    """Vẽ quân X như viên sỏi nâu và quân O như viên rêu phát sáng."""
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


# ===== BA MÀN HÌNH CỦA TRÒ CHƠI =====
CX = WIDTH // 2


class Screen:
    def __init__(self, app):
        self.app = app
        self.layout(app.w, app.h)

    def layout(self, w, h):
        """Tinh lai moi kich thuoc theo cua so. Goi luc khoi tao va moi khi resize."""
        self.w, self.h = w, h
        self.u = max(0.35, min(w / WIDTH, h / HEIGHT))  # he so phong to, khong cho nho qua
        self.cx, self.cy = w // 2, h // 2
        # nut am thanh luon dinh o goc phai tren cua so that
        self.buttons = [Button("", (w - self.px(100), self.px(42)), self.sz(150, 42),
                               self.app.toggle_sound, font_size=self.px(16))]
        self.build()

    def build(self):
        """Lop con ghi de de tao them nut."""

    # --- Ham doi toa do thiet ke (1100x720) sang pixel that ---
    def px(self, v):
        return max(1, int(v * self.u))

    def sz(self, w, h):
        return (self.px(w), self.px(h))

    def P(self, x, y):
        return (int(self.cx + (x - WIDTH / 2) * self.u), int(self.cy + (y - HEIGHT / 2) * self.u))

    def R(self, x, y, w, h):
        """Hinh chu nhat: (x, y) la goc trai tren theo toa do thiet ke."""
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
        self.buttons.append(Button("START", self.P(CX, 560), self.sz(280, 76),
                                   lambda: self.app.go("settings"), font_size=self.px(30)))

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
        self.ai_future: Future | None = None
        self.ai_error = None
        self.popup_started = None
        self.popup_buttons = []
        super().__init__(app)  # se goi layout() -> build()
        self.sync_popup()

    @property
    def controller(self):
        return self.app.controller

    @property
    def ai_running(self):
        future = getattr(self, "ai_future", None)
        return future is not None and not future.done()

    @property
    def popup_open(self):
        if self.ai_future is not None:
            return False
        return self.controller.game_over or self.ai_error is not None

    def build(self):
        self.view = BoardView(self.controller.board_size, self.P(390, HEIGHT // 2), self.u)
        fs = self.px(22)
        x = 900
        self.buttons.append(Button("Restart", self.P(x, 430), self.sz(220, 58), self.restart, font_size=fs))
        self.buttons.append(Button("Settings", self.P(x, 510), self.sz(220, 58),
                                   lambda: self.app.go("settings"), font_size=fs))
        self.buttons.append(Button("Main menu", self.P(x, 590), self.sz(220, 58),
                                   lambda: self.app.go("intro"), font_size=fs))
        if self.popup_open:
            self.make_popup_buttons()

    def restart(self):
        if self.ai_running:
            return
        self.controller.restart_game()
        self.ai_future = None
        self.ai_error = None
        self.popup_started = None
        self.popup_buttons = []

    def make_popup_buttons(self):
        fs = self.px(22)
        self.popup_buttons = [
            Button("Restart", self.P(CX - 105, 495), self.sz(180, 56), self.restart, font_size=fs),
            Button("Main menu", self.P(CX + 105, 495), self.sz(180, 56),
                   lambda: self.app.go("intro"), font_size=fs),
        ]

    def sync_popup(self):
        if self.popup_open:
            if self.popup_started is None:
                self.popup_started = pygame.time.get_ticks()
            self.make_popup_buttons()
        else:
            self.popup_started = None
            self.popup_buttons = []

    def finish_ai_future(self):
        future = getattr(self, "ai_future", None)
        if future is None or not future.done():
            return
        self.ai_future = None
        try:
            future.result()
        except Exception as error:
            self.ai_error = f"{type(error).__name__}: {error}"
        self.sync_popup()

    def wait_for_ai(self):
        if self.ai_future is not None:
            try:
                self.ai_future.result()
            except Exception as error:
                self.ai_error = f"{type(error).__name__}: {error}"
            self.ai_future = None
            self.sync_popup()

    def handle(self, event):
        self.finish_ai_future()
        if self.ai_running:
            self.buttons[0].handle(event)
            return
        if self.popup_open:
            for button in self.buttons[:1] + self.popup_buttons:
                if button.handle(event):
                    break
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
        if self.popup_open or self.ai_running or self.controller.game_over:
            return
        if self.controller.mode == "pvp":
            self.controller.handle_move(row, col)
            self.sync_popup()
        elif self.controller.current_player == PLAYER_HUMAN:
            self.ai_future = self.app.ai_executor.submit(
                self.controller.handle_human_move, row, col
            )

    def draw(self, surface):
        self.finish_ai_future()
        self.sync_popup()
        super().draw(surface)
        P, px = self.P, self.px
        cell = self.view.cell_at(pygame.mouse.get_pos())
        if cell and (self.ai_running or self.popup_open):
            cell = None
        board = [row[:] for row in self.controller.board]
        grid = [[SYMBOLS[value] for value in row] for row in board]
        self.view.draw(surface, grid, cell)
        panel(surface, self.R(765, 100, 270, 260))
        controller = self.controller
        mode = "Player vs Player" if controller.mode == "pvp" else "Player vs Computer"
        text(surface, mode, px(22), P(900, 140), bold=True)
        text(surface, f"Board {controller.board_size} x {controller.board_size}, "
             f"{controller.win_length} in a row", px(18), P(900, 178))
        if self.ai_running:
            ms = pygame.time.get_ticks()
            draw_sprite(surface, draw_robot, P(885, 270), self.u, 260, ms)
            text(surface, "Computer is thinking" + "." * (ms // 350 % 4), px(18), P(900, 332))
        else:
            text(surface, "Turn", px(20), P(900, 235))
            text(surface, SYMBOLS[controller.current_player], px(38), P(900, 297), bold=True)
        self.draw_buttons(surface)
        if self.ai_error is not None:
            self.draw_error_popup(surface)
        elif self.popup_open:
            self.draw_popup(surface)

    def draw_popup(self, surface):
        P, px = self.P, self.px
        ms = pygame.time.get_ticks() - self.popup_started
        controller = self.controller
        pvc = controller.mode == "pvc"
        lost = pvc and controller.winner == PLAYER_AI
        shade = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        shade.fill((10, 18, 40, 190) if lost else (0, 0, 0, 150))
        surface.blit(shade, (0, 0))
        if lost:
            draw_rain(surface, ms, self.w, self.h)
        elif not controller.is_draw:
            draw_fireworks(surface, ms, self.w, self.h)

        grow = min(1.0, 0.6 + ms / 500)  # popup phong to dan
        box = pygame.Rect(0, 0, int(px(460) * grow), int(px(380) * grow))
        box.center = (self.cx, self.cy)
        panel(surface, box, (46, 54, 72) if lost else (60, 40, 24), alpha=245)
        if grow < 1:
            return

        if controller.is_draw:
            title, note = "DRAW!", "Both sides are evenly matched"
            draw_piece(surface, "X", P(CX - 55, 270), px(42))
            draw_piece(surface, "O", P(CX + 55, 270), px(42))
        elif lost:
            title, note = "YOU LOST", "The computer won this game. Try again!"
            draw_sprite(surface, draw_cloud, P(CX, 255), self.u, 200)
        else:
            winner = SYMBOLS[controller.winner]
            title = "VICTORY!" if pvc else f"{winner} WINS!"
            note = "You beat the computer" if pvc else "Congratulations to the winner"
            draw_piece(surface, winner, P(CX, 262 + math.sin(ms / 250) * 7), px(52))
        text(surface, title, px(40), P(CX, 368), bold=True)
        text(surface, note, px(19), P(CX, 420))
        for button in self.popup_buttons:
            button.draw(surface)

    def draw_error_popup(self, surface):
        P, px = self.P, self.px
        shade = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 180))
        surface.blit(shade, (0, 0))
        box = self.R(CX - 270, 185, 540, 350)
        panel(surface, box, (68, 42, 34), alpha=245)
        text(surface, "AI ERROR", px(34), P(CX, 245), bold=True)
        message = f"{self.ai_error}"
        error_font = font(px(16))
        words = message.split()
        lines = []
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if error_font.size(candidate)[0] > px(460) and line:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        for index, line in enumerate(lines[:5]):
            text(surface, line, px(16), P(CX, 300 + index * 28))
        for button in self.popup_buttons:
            button.draw(surface)


# ===== KHỞI TẠO VÀ VẬN HÀNH ỨNG DỤNG =====
class CaroApp:
    def __init__(self, controller):
        self.controller = controller
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Caro Rừng Xanh")
        self.window = pygame.display.set_mode(
            (WIDTH, HEIGHT), pygame.RESIZABLE)
        self.w, self.h = WIDTH, HEIGHT
        self.clock = pygame.time.Clock()
        self.settings = {"mode": controller.mode, "size": controller.board_size}
        self.ai_executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="caro-ai"
        )
        self.sound_on = True
        self.running = True
        self.start_ambience()
        self.screens = {"intro": IntroScreen, "settings": SettingsScreen, "play": PlayScreen}
        self.go("intro")

    def start_ambience(self):
        try:
            pygame.mixer.music.load(make_ambience(), "wav")
            pygame.mixer.music.set_volume(0.6)
            pygame.mixer.music.play(-1)  # Lặp lại âm thanh nền cho đến khi đóng ứng dụng.
        except pygame.error as error:
            print("Không phát được âm thanh:", error)

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        if self.sound_on:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()

    def start_game(self):
        """Áp dụng lựa chọn trên màn hình cài đặt vào controller trước khi chơi."""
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
        if isinstance(getattr(self, "screen", None), PlayScreen):
            self.screen.finish_ai_future()
            if self.screen.ai_running:
                return
        if isinstance(getattr(self, "screen", None), PlayScreen) and name != "play":
            self.controller.clear_saved_game()
        self.screen = self.screens[name](self)

    def run(self):
        try:
            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        if isinstance(self.screen, PlayScreen):
                            self.screen.wait_for_ai()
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
            # Đợi lượt AI đang chạy kết thúc trước khi giải phóng Pygame, tránh
            # để lại luồng nền truy cập controller sau khi ứng dụng đã đóng.
            self.ai_executor.shutdown(wait=True)
            pygame.quit()