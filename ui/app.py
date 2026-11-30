"""Giao diện cờ caro (pygame). Cài: pip install pygame-ce  |  Chạy: python ui.py

Người làm logic nối vào PlayScreen.on_cell_click(row, col).
"""
import io
import math
import random
import struct
import wave
from functools import lru_cache
from pathlib import Path

import pygame

class CaroApp:
    def __init__(self, controller):
        self.controller = controller
        self.app = App(controller)

    def run(self):
        self.app.run()

# ===== MÀU, FONT, NỀN =====
WIDTH, HEIGHT = 1100, 720
HERE = Path(__file__).resolve().parent

CREAM = (250, 240, 214)
DARK = (46, 30, 16)
WOOD = (205, 160, 104)
WOOD_DARK = (112, 74, 42)
BARK = (84, 55, 34)
GREEN = (74, 124, 52)
GREEN_LIGHT = (126, 240, 110)


@lru_cache(maxsize=None)
def font(size, bold=False):
    # Font có sẵn trong máy, hiển thị được tiếng Việt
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
def background():
    """Dùng background.png (hoặc .jpg) cạnh ui.py nếu có, không thì tự vẽ khu rừng."""
    for name in ("background.png", "background.jpg"):
        path = HERE / name
        if path.exists():
            image = pygame.image.load(str(path)).convert()
            return pygame.transform.smoothscale(image, (WIDTH, HEIGHT))

    rng = random.Random(7)
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):  # trời sáng ở trên, đất tối ở dưới
        t = y / HEIGHT
        color = [int(a + (b - a) * t) for a, b in zip((176, 204, 128), (28, 55, 28))]
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))
    for _ in range(26):  # thân cây phía xa
        x, w = rng.randrange(WIDTH), rng.randrange(14, 46)
        trunk = pygame.Surface((w, HEIGHT), pygame.SRCALPHA)
        trunk.fill((52, 66, 34, rng.randrange(60, 150)))
        bg.blit(trunk, (x, 0))
    small = pygame.transform.smoothscale(bg, (WIDTH // 8, HEIGHT // 8))  # làm mờ
    bg = pygame.transform.smoothscale(small, (WIDTH, HEIGHT))
    greens = [(46, 92, 36), (70, 122, 44), (104, 152, 54), (36, 74, 34)]
    for _ in range(1100):  # lá viền quanh khung hình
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
    for _ in range(70):  # hoa nhỏ
        x = rng.choice([rng.randrange(0, 150), rng.randrange(WIDTH - 150, WIDTH)])
        y = rng.randrange(HEIGHT - 170, HEIGHT)
        pygame.draw.circle(bg, rng.choice([(130, 140, 232), (240, 240, 232)]), (x, y), 4)
        pygame.draw.circle(bg, (250, 215, 90), (x, y), 1)
    return bg


def panel(surface, rect, color=(60, 40, 24), alpha=215, radius=22):
    layer = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(layer, (*color, alpha), layer.get_rect(), border_radius=radius)
    pygame.draw.rect(layer, (*WOOD, 255), layer.get_rect(), 3, border_radius=radius)
    surface.blit(layer, rect)


# ===== ÂM THANH =====
def make_ambience():
    """Tạo tiếng chim hót và lá xào xạc ngay trong bộ nhớ."""
    RATE, SECONDS = 44100, 16
    rng = random.Random(11)
    total = RATE * SECONDS
    data = [0.0] * total

    low = slow = 0.0
    for i in range(total):  # lá xào xạc: nhiễu đã lọc, to nhỏ theo "cơn gió"
        noise = rng.uniform(-1, 1)
        low += 0.45 * (noise - low)
        slow += 0.05 * (noise - slow)
        t = i / total
        gust = 0.55 + 0.3 * math.sin(2 * math.pi * 3 * t) + 0.15 * math.sin(2 * math.pi * 7 * t)
        data[i] = (low - slow) * 0.16 * gust
        if rng.random() < 0.0007 * gust:  # tiếng lá chạm nhau
            for k in range(300):
                data[(i + k) % total] += rng.uniform(-1, 1) * 0.07 * math.exp(-k / 70)

    when = 0.8
    while when < SECONDS - 1.5:  # chim hót từng đợt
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


# ===== NÚT BẤM =====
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


# ===== BÀN CỜ =====
class BoardView:
    def __init__(self, size, center, max_side=560):
        self.size = size
        self.cell = min(max_side // size, 120)  # ô tự co theo cỡ bàn
        side = self.cell * size
        self.rect = pygame.Rect(0, 0, side, side)
        self.rect.center = center
        self.wood = self._make_wood(self.rect.inflate(44, 44).size)

    def _make_wood(self, size):
        rng = random.Random(3)
        wood = pygame.Surface(size, pygame.SRCALPHA)
        wood.fill(WOOD)
        cx, cy = size[0] // 2, size[1] // 2
        for r in range(12, size[0], 17):  # vân gỗ
            pygame.draw.circle(wood, (188, 140, 88), (cx + rng.randint(-3, 3), cy), r, 2)
        mask = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255), mask.get_rect(), border_radius=34)
        wood.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        pygame.draw.rect(wood, BARK, wood.get_rect(), 9, border_radius=34)
        return wood

    def cell_at(self, pos):
        if not self.rect.collidepoint(pos):
            return None
        return ((pos[1] - self.rect.y) // self.cell, (pos[0] - self.rect.x) // self.cell)

    def cell_rect(self, row, col):
        return pygame.Rect(self.rect.x + col * self.cell, self.rect.y + row * self.cell,
                           self.cell, self.cell)

    def draw(self, surface, grid, hover=None):
        outer = self.wood.get_rect(center=self.rect.center)
        pygame.draw.rect(surface, (25, 35, 15), outer.move(0, 10), border_radius=34)
        surface.blit(self.wood, outer)
        if hover:
            pygame.draw.rect(surface, (236, 205, 148), self.cell_rect(*hover))
        for i in range(self.size + 1):
            offset = i * self.cell
            x, y = self.rect.x + offset, self.rect.y + offset
            pygame.draw.line(surface, WOOD_DARK, (x, self.rect.top), (x, self.rect.bottom), 2)
            pygame.draw.line(surface, WOOD_DARK, (self.rect.left, y), (self.rect.right, y), 2)
        for row in range(self.size):
            for col in range(self.size):
                if grid[row][col]:
                    draw_piece(surface, grid[row][col], self.cell_rect(row, col).center,
                               int(self.cell * 0.41))


def draw_piece(surface, mark, center, r):
    """X là viên sỏi nâu, O là viên rêu phát sáng."""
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


# ===== 3 MÀN HÌNH =====
CX = WIDTH // 2


class Screen:
    def __init__(self, app):
        self.app = app
        self.buttons = [Button("", (WIDTH - 100, 42), (150, 42),
                               app.toggle_sound, font_size=16)]

    def handle(self, event):
        for button in self.buttons:
            if button.handle(event):
                return True
        return False

    def draw(self, surface):
        surface.blit(background(), (0, 0))

    def draw_buttons(self, surface):
        self.buttons[0].label = "Âm thanh: " + ("bật" if self.app.sound_on else "tắt")
        for button in self.buttons:
            button.draw(surface)


class IntroScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.buttons.append(Button("BẮT ĐẦU", (CX, 560), (280, 76),
                                   lambda: app.go("settings"), font_size=30))

    def draw(self, surface):
        super().draw(surface)
        panel(surface, pygame.Rect(CX - 330, 105, 660, 370), alpha=185)
        text(surface, "CARO RỪNG XANH", 52, (CX, 180), bold=True)
        text(surface, "Đặt quân giữa tiếng chim và lá", 22, (CX, 240))
        bob = math.sin(pygame.time.get_ticks() / 500) * 8  # quân cờ nhấp nhô
        draw_piece(surface, "X", (CX - 80, int(360 + bob)), 58)
        draw_piece(surface, "O", (CX + 80, int(360 - bob)), 58)
        self.draw_buttons(surface)


class SettingsScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        s = app.settings
        for x, key, label in ((CX - 135, "pvp", "Người vs Người"), (CX + 135, "pvc", "Người vs Máy")):
            self.buttons.append(Button(label, (x, 265), (250, 70),
                                       lambda k=key: s.update(mode=k),
                                       lambda k=key: s["mode"] == k))
        for x, n in ((CX - 180, 3), (CX, 10), (CX + 180, 15)):
            self.buttons.append(Button(f"{n} x {n}", (x, 420), (150, 70),
                                       lambda v=n: s.update(size=v),
                                       lambda v=n: s["size"] == v))
        self.buttons.append(Button("Quay lại", (CX - 130, 560), (220, 64), lambda: app.go("intro")))
        self.buttons.append(Button("Chơi", (CX + 130, 560), (220, 64), lambda: app.go("play")))

    def draw(self, surface):
        super().draw(surface)
        panel(surface, pygame.Rect(CX - 330, 90, 660, 530))
        text(surface, "CÀI ĐẶT", 40, (CX, 145), bold=True)
        text(surface, "Chế độ chơi", 22, (CX, 205))
        text(surface, "Cỡ bàn cờ", 22, (CX, 360))
        self.draw_buttons(surface)


class PlayScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.size = app.settings["size"]
        self.view = BoardView(self.size, (390, HEIGHT // 2))
        self.reset()
        x = 900
        self.buttons.append(Button("Chơi lại", (x, 430), (220, 58), self.reset))
        self.buttons.append(Button("Cài đặt", (x, 510), (220, 58), lambda: app.go("settings")))
        self.buttons.append(Button("Menu chính", (x, 590), (220, 58), lambda: app.go("intro")))

    def reset(self):
        self.app.controller.restart_game()

    @property
    def grid(self):
        board = self.app.controller.board
        return [
            [
                "X" if cell == self.app.controller.HUMAN_PLAYER
                else "O" if cell == self.app.controller.COMPUTER_PLAYER
                else ""
                for cell in row
            ]
            for row in board
        ]

    @property
    def turn(self):
        return (
            "X"
            if self.app.controller.current_player == self.app.controller.HUMAN_PLAYER
            else "O"
        )

    def handle(self, event):
        if super().handle(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            cell = self.view.cell_at(event.pos)
            if cell is not None:
                self.on_cell_click(*cell)

    def on_cell_click(self, row, col):
        self.app.controller.handle_move(row, col)

    def draw(self, surface):
        super().draw(surface)
        cell = self.view.cell_at(pygame.mouse.get_pos())
        if cell and self.grid[cell[0]][cell[1]]:
            cell = None
        self.view.draw(surface, self.grid, cell)
        panel(surface, pygame.Rect(765, 100, 270, 260))
        mode = "Người vs Người" if self.app.settings["mode"] == "pvp" else "Người vs Máy"
        text(surface, mode, 22, (900, 140), bold=True)
        text(surface, f"Bàn {self.size} x {self.size}", 18, (900, 178))
        controller = self.app.controller
        if controller.game_over:
            if controller.is_draw:
                result = "Hòa!"
            else:
                winner = "X" if controller.winner == controller.HUMAN_PLAYER else "O"
                result = f"{winner} chiến thắng!"
            text(surface, result, 20, (900, 245), bold=True)
        else:
            text(surface, "Lượt đi", 20, (900, 235))
            draw_piece(surface, self.turn, (900, 297), 38)
        self.draw_buttons(surface)


# ===== CHẠY APP =====
class App:
    def __init__(self, controller):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Caro Rừng Xanh")
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
        self.clock = pygame.time.Clock()
        self.controller = controller
        self.settings = {"mode": "pvp", "size": 15}
        self.sound_on = True
        self.running = True
        self.start_ambience()
        self.screens = {"intro": IntroScreen, "settings": SettingsScreen, "play": PlayScreen}
        self.go("intro")

    def start_ambience(self):
        try:
            pygame.mixer.music.load(make_ambience(), "wav")
            pygame.mixer.music.set_volume(0.6)
            pygame.mixer.music.play(-1)  # lặp mãi
        except pygame.error as error:
            print("Không phát được âm thanh:", error)

    def toggle_sound(self):
        self.sound_on = not self.sound_on
        if self.sound_on:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()

    def go(self, name):
        if name == "play":
            self.controller.configure_game(
                self.settings["size"],
                self.settings["mode"],
            )
        self.screen = self.screens[name](self)

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.screen.handle(event)
            self.screen.draw(self.window)
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()