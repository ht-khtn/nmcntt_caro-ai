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


@lru_cache(maxsize=None)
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
def background():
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


def draw_fireworks(surface, ms):
    colors = [(255, 214, 80), (255, 110, 130), (110, 220, 255), (150, 255, 130), (220, 150, 255)]
    layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for slot in range(5):  # Tạo năm chùm pháo nổ so le để hiệu ứng liên tục hơn.
        shifted = ms + slot * 320
        round_no, age = shifted // 1600, (shifted % 1600) / 1600
        rng = random.Random(round_no * 10 + slot)
        x = rng.choice([rng.randint(70, 340), rng.randint(760, 1030)])
        y = rng.randint(90, 460)
        color = rng.choice(colors)
        spread = 150 * (1 - (1 - age) ** 3)
        alpha = int(255 * (1 - age))
        for i in range(36):
            angle = 2 * math.pi * i / 36
            reach = spread * (1 if i % 2 else 0.65)
            px = x + math.cos(angle) * reach
            py = y + math.sin(angle) * reach + 60 * age * age  # Làm tia pháo rơi xuống theo thời gian.
            tail = (x + (px - x) * 0.82, y + (py - y) * 0.82)
            pygame.draw.line(layer, (*color, alpha // 2), tail, (px, py), 2)
            pygame.draw.circle(layer, (*color, alpha), (px, py), 3)
    surface.blit(layer, (0, 0))


def draw_rain(surface, ms):
    rng = random.Random(5)
    for _ in range(130):
        x = rng.randrange(WIDTH + 100)
        speed = rng.uniform(0.35, 0.65)
        y = (rng.randrange(HEIGHT) + ms * speed) % HEIGHT
        pygame.draw.line(surface, (150, 185, 225), (x, y), (x - 5, y + 18), 2)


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
    def __init__(self, size, center, max_side=560):
        self.size = size
        self.cell = min(max_side // size, 120)  # Giảm kích thước ô khi bàn cờ lớn để vừa khung hiển thị.
        side = self.cell * size
        self.rect = pygame.Rect(0, 0, side, side)
        self.rect.center = center
        self.wood = self._make_wood(self.rect.inflate(44, 44).size)

    def _make_wood(self, size):
        rng = random.Random(3)
        wood = pygame.Surface(size, pygame.SRCALPHA)
        wood.fill(WOOD)
        cx, cy = size[0] // 2, size[1] // 2
        for r in range(12, size[0], 17):  # Vẽ các vòng cung mảnh để mô phỏng vân gỗ.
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
        bob = math.sin(pygame.time.get_ticks() / 500) * 8  # Làm hai quân cờ nhấp nhô nhẹ trên màn hình giới thiệu.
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
        self.buttons.append(
            Button("Chơi", (CX + 130, 560), (220, 64), app.start_game)
        )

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
        self.controller = app.controller
        self.size = self.controller.board_size
        self.view = BoardView(self.size, (390, HEIGHT // 2))
        self.win_length = self.controller.win_length
        self.thinking = False
        self.ai_future: Future[bool] | None = None
        self.result = None
        self.result_started = 0
        self.popup_buttons = []
        x = 900
        self.buttons.append(Button("Chơi lại", (x, 430), (220, 58), self.reset))
        self.buttons.append(Button("Cài đặt", (x, 510), (220, 58), lambda: app.go("settings")))
        self.buttons.append(Button("Menu chính", (x, 590), (220, 58), lambda: app.go("intro")))

    def reset(self):
        # Controller là chủ sở hữu duy nhất của bàn cờ và trạng thái lượt chơi.
        # Khi chơi lại, chỉ yêu cầu controller đặt lại ván; giao diện chỉ xóa
        # trạng thái trình bày như hiệu ứng đang suy nghĩ hoặc cửa sổ kết quả.
        self.controller.restart_game()
        self.thinking = False
        self.ai_future = None
        self.result = None
        self.result_started = 0
        self.popup_buttons = []

    # --- Trạng thái hiển thị ---
    def set_thinking(self, value):
        """Đánh dấu giao diện đang chờ controller xử lý lượt của AI."""
        self.thinking = value

    def show_result(self, winner):
        """Hiện kết quả: X, O hoặc hòa; ở chế độ đấu máy, người chơi là X."""
        self.thinking = False
        self.result = winner
        self.result_started = pygame.time.get_ticks()
        self.popup_buttons = [
            Button("Chơi lại", (CX - 105, 495), (180, 56), self.reset),
            Button("Menu chính", (CX + 105, 495), (180, 56), lambda: self.app.go("intro")),
        ]

    def handle(self, event):
        self._sync_result()
        if self.result:
            # Khi cửa sổ kết quả hiện ra, chỉ nút âm thanh và nút trong cửa sổ
            # được nhận thao tác; các nút phía sau không được bấm xuyên qua.
            for button in self.buttons[:1] + self.popup_buttons:
                if button.handle(event):
                    break
            return
        if self.thinking:
            # Trong lúc AI đang chạy, chỉ cho phép đổi âm thanh. Các nút chơi
            # lại hoặc đổi màn hình phải bị khóa để không sửa bàn cờ giữa lượt.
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
        """Chuyển nước đi cho controller và cập nhật hiệu ứng theo kết quả."""
        if self.result or self.thinking:
            return
        # Controller kiểm tra lượt, cập nhật bàn cờ, xét thắng/hòa và gọi AI
        # ở chế độ người đấu với máy. Giao diện không tự gọi AI hoặc sửa bàn cờ.
        if self.controller.mode == "pvc":
            self.set_thinking(True)
            self.ai_future = self.app.ai_executor.submit(
                self.controller.handle_move, row, col
            )
            return
        self.controller.handle_move(row, col)
        self._sync_result()

    def update_ai(self):
        # Chờ tác vụ điều khiển hoàn tất trên luồng nền để hoạt ảnh và cửa sổ
        # vẫn phản hồi trong lúc AI tính toán; lấy kết quả tại luồng giao diện
        # để lỗi từ controller không bị che giấu.
        if self.ai_future is None or not self.ai_future.done():
            return
        future = self.ai_future
        try:
            future.result()
        finally:
            self.ai_future = None
            self.set_thinking(False)
        self._sync_result()

    def _sync_result(self):
        """Đổi trạng thái kết thúc của controller thành cửa sổ kết quả một lần."""
        if (
            self.result is not None
            or self.ai_future is not None
            or not self.controller.game_over
        ):
            return
        if self.controller.is_draw:
            self.show_result("draw")
        else:
            self.show_result(SYMBOLS[self.controller.winner])

    def draw(self, surface):
        self.update_ai()
        super().draw(surface)
        cell = self.view.cell_at(pygame.mouse.get_pos())
        if cell is not None and (
            self.thinking
            or self.result
            or not self.controller.board_model.is_valid_move(*cell)
        ):
            cell = None
        grid = [[SYMBOLS[value] for value in row] for row in self.controller.board]
        self.view.draw(surface, grid, cell)
        panel(surface, pygame.Rect(765, 100, 270, 260))
        mode = "Người vs Người" if self.controller.mode == "pvp" else "Người vs Máy"
        text(surface, mode, 22, (900, 140), bold=True)
        text(surface, f"Bàn {self.size} x {self.size}, thắng {self.win_length}", 18, (900, 178))
        if self.thinking:
            ms = pygame.time.get_ticks()
            draw_robot(surface, (885, 270), ms)
            text(surface, "Máy đang suy nghĩ" + "." * (ms // 350 % 4), 18, (900, 332))
        else:
            text(surface, "Lượt đi", 20, (900, 235))
            if not self.controller.game_over:
                draw_piece(
                    surface,
                    SYMBOLS[self.controller.current_player],
                    (900, 297),
                    38,
                )
        self.draw_buttons(surface)
        if self.result:
            self.draw_popup(surface)

    def draw_popup(self, surface):
        ms = pygame.time.get_ticks() - self.result_started
        pvc = self.controller.mode == "pvc"
        lost = pvc and self.result == "O"
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((10, 18, 40, 190) if lost else (0, 0, 0, 150))
        surface.blit(shade, (0, 0))
        if lost:
            draw_rain(surface, ms)
        elif self.result != "draw":
            draw_fireworks(surface, ms)

        box = pygame.Rect(0, 0, 460, 380)
        grow = min(1.0, 0.6 + ms / 500)  # Phóng to hộp kết quả trong nửa giây đầu.
        box.size = (int(460 * grow), int(380 * grow))
        box.center = (CX, HEIGHT // 2)
        panel(surface, box, (46, 54, 72) if lost else (60, 40, 24), alpha=245)
        if grow < 1:
            return

        if self.result == "draw":
            title, note = "HÒA!", "Hai bên ngang tài ngang sức"
            draw_piece(surface, "X", (CX - 55, 270), 42)
            draw_piece(surface, "O", (CX + 55, 270), 42)
        elif lost:
            title, note = "THẤT BẠI", "Máy thắng ván này. Thử lại nhé!"
            draw_cloud(surface, (CX, 255))
        else:
            title = "CHIẾN THẮNG!" if pvc else f"{self.result} THẮNG!"
            note = "Bạn đã hạ được máy" if pvc else "Chúc mừng người chiến thắng"
            draw_piece(surface, self.result, (CX, int(262 + math.sin(ms / 250) * 7)), 52)
        text(surface, title, 40, (CX, 368), bold=True)
        text(surface, note, 19, (CX, 420))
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
            (WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE
        )
        self.clock = pygame.time.Clock()
        self.settings = {"mode": "pvp", "size": controller.board_size}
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

    def go(self, name):
        if isinstance(getattr(self, "screen", None), PlayScreen) and name != "play":
            self.controller.clear_saved_game()
        self.screen = self.screens[name](self)

    def run(self):
        try:
            while self.running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        # tui thêm khúc này để có thể thoát
                        if self.controller.confirm_exit(
                            save_current_game=isinstance(self.screen, PlayScreen)
                        ):
                            self.running = False
                    else:
                        self.screen.handle(event)
                self.screen.draw(self.window)
                pygame.display.flip()
                self.clock.tick(60)
        finally:
            # Đợi lượt AI đang chạy kết thúc trước khi giải phóng Pygame, tránh
            # để lại luồng nền truy cập controller sau khi ứng dụng đã đóng.
            self.ai_executor.shutdown(wait=True)
            pygame.quit()