from __future__ import annotations

from dataclasses import dataclass

from game.board import DEFAULT_BOARD_SIZE, PLAYER_AI, PLAYER_HUMAN, Board
from game.rules import DEFAULT_WIN_LENGTH, check_win, get_winning_cells

Coord = tuple[int, int]
MoveRecord = tuple[int, int, int]

DIFFICULTY_LEVELS: tuple[str, ...] = ("easy", "medium", "hard", "expert")
TARGET_PLIES_TIERS: tuple[int, ...] = (3, 5, 7, 9)


@dataclass(frozen=True)
class Puzzle:
    """Thông tin một màn giải đố Caro với duy nhất một chuỗi nước thắng chuẩn."""

    id: int
    title: str
    description: str
    difficulty: str
    target_plies: int
    initial_moves: tuple[MoveRecord, ...]
    solution: tuple[Coord, ...]
    board_size: int = DEFAULT_BOARD_SIZE
    win_length: int = DEFAULT_WIN_LENGTH
    block_both_ends: bool = True
    player_to_move: int = PLAYER_HUMAN
    opponent: int = PLAYER_AI

    @property
    def hint(self) -> Coord:
        """Trả về nước đi đầu tiên của lời giải duy nhất."""
        return self.solution[0]

    @property
    def max_player_moves(self) -> int:
        """Số nước tối đa của người chơi trong ``target_plies`` bước (cả 2 bên)."""
        return (self.target_plies + 1) // 2

    def build_board(self) -> Board:
        """Khởi tạo đối tượng ``Board`` mới với các quân ban đầu của màn chơi."""
        board = Board(size=self.board_size)
        for row, col, player in self.initial_moves:
            if not board.place_move(row, col, player):
                raise ValueError(
                    f"Invalid initial move {(row, col, player)} in puzzle {self.id}."
                )
        return board

    def to_dict(self) -> dict[str, object]:
        """Chuyển màn giải đố sang dict thuần để UI/Controller dễ dùng hoặc lưu trữ."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "difficulty": self.difficulty,
            "target_plies": self.target_plies,
            "max_player_moves": self.max_player_moves,
            "board_size": self.board_size,
            "win_length": self.win_length,
            "block_both_ends": self.block_both_ends,
            "player_to_move": self.player_to_move,
            "opponent": self.opponent,
            "initial_moves": [list(m) for m in self.initial_moves],
            "solution": [list(c) for c in self.solution],
            "hint": list(self.hint),
        }


# 40 màn giải đố được sắp xếp nghiêm ngặt theo số bước tăng dần (3 -> 5 -> 7 -> 9),
# không quay lại độ khó thấp hơn. Mỗi màn chỉ có DUY NHẤT 1 cách thắng chuẩn.
# - Màn 1-10:  3 bước (Người chơi 2 nước, AI đỡ 1 nước)
# - Màn 11-20: 5 bước (Người chơi 3 nước, AI đỡ 2 nước)
# - Màn 21-30: 7 bước (Người chơi 4 nước, AI đỡ 3 nước)
# - Màn 31-40: 9 bước (Người chơi 5 nước, AI đỡ 4 nước)
PUZZLES: tuple[Puzzle, ...] = (
    Puzzle(
        id=1,
        title='Tứ mở #1',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((2, 12, 1), (3, 11, 1), (4, 10, 1), (2, 13, 2), (3, 8, 2), (3, 12, 2), (7, 10, 2)),
        solution=((5, 9), (6, 8), (1, 13)),
    ),
    Puzzle(
        id=2,
        title='Tứ mở #2',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((5, 8, 1), (6, 7, 1), (8, 5, 1), (6, 5, 2), (6, 10, 2), (7, 5, 2)),
        solution=((7, 6), (4, 9), (9, 4)),
    ),
    Puzzle(
        id=3,
        title='Tứ mở #3',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((7, 12, 1), (8, 11, 1), (10, 9, 1), (8, 10, 2), (10, 7, 2), (12, 9, 2), (12, 10, 2)),
        solution=((9, 10), (6, 13), (11, 8)),
    ),
    Puzzle(
        id=4,
        title='Tứ mở #4',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((3, 3, 1), (5, 5, 1), (6, 6, 1), (1, 3, 2), (3, 4, 2), (7, 6, 2)),
        solution=((4, 4), (7, 7), (2, 2)),
    ),
    Puzzle(
        id=5,
        title='Tứ mở #5',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((9, 9, 1), (11, 9, 1), (12, 9, 1), (6, 9, 2), (12, 8, 2)),
        solution=((10, 9), (13, 9), (8, 9)),
    ),
    Puzzle(
        id=6,
        title='Song tứ #1',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((8, 8, 1), (8, 9, 1), (8, 11, 1), (9, 8, 1), (10, 9, 1), (12, 11, 1), (6, 11, 2), (7, 6, 2), (7, 8, 2), (8, 12, 2), (13, 10, 2)),
        solution=((8, 7), (8, 10), (11, 10)),
    ),
    Puzzle(
        id=7,
        title='Song tứ #2',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((4, 9, 1), (5, 8, 1), (7, 6, 1), (8, 3, 1), (8, 4, 1), (8, 6, 1), (3, 10, 2), (6, 3, 2), (8, 2, 2), (9, 6, 2), (10, 7, 2)),
        solution=((8, 5), (8, 7), (6, 7)),
    ),
    Puzzle(
        id=8,
        title='Song tứ #3',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((5, 4, 1), (5, 5, 1), (6, 4, 1), (6, 6, 1), (8, 4, 1), (8, 8, 1), (3, 3, 2), (3, 4, 2), (7, 3, 2), (10, 7, 2)),
        solution=((4, 4), (7, 4), (7, 7)),
    ),
    Puzzle(
        id=9,
        title='Song tứ #4',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((4, 5, 1), (6, 7, 1), (7, 8, 1), (8, 5, 1), (8, 7, 1), (8, 8, 1), (3, 4, 2), (5, 9, 2), (7, 5, 2), (8, 10, 2), (11, 5, 2)),
        solution=((8, 9), (5, 6), (8, 6)),
    ),
    Puzzle(
        id=10,
        title='Song tứ #5',
        description='Đi trước và ép thắng duy nhất sau 3 bước (2 nước của bạn).',
        difficulty='easy',
        target_plies=3,
        initial_moves=((8, 6, 1), (8, 8, 1), (8, 9, 1), (9, 6, 1), (11, 8, 1), (12, 9, 1), (7, 4, 2), (8, 4, 2), (10, 4, 2), (12, 10, 2), (12, 12, 2)),
        solution=((8, 5), (8, 7), (10, 7)),
    ),
    Puzzle(
        id=11,
        title='Chiếu tứ kết mở #1',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((4, 7, 1), (4, 8, 1), (4, 9, 1), (6, 8, 1), (7, 9, 1), (1, 8, 2), (4, 10, 2), (6, 10, 2), (7, 8, 2)),
        solution=((4, 6), (4, 5), (5, 7), (8, 10), (3, 5)),
    ),
    Puzzle(
        id=12,
        title='Chiếu tứ kết mở #2',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((6, 9, 1), (7, 8, 1), (8, 3, 1), (9, 6, 1), (11, 6, 1), (5, 10, 2), (7, 4, 2), (9, 1, 2), (13, 7, 2)),
        solution=((10, 5), (8, 7), (9, 4), (12, 7), (7, 2)),
    ),
    Puzzle(
        id=13,
        title='Chiếu tứ kết mở #3',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((7, 8, 1), (7, 9, 1), (8, 8, 1), (9, 8, 1), (9, 11, 1), (5, 8, 2), (6, 6, 2), (6, 10, 2), (8, 5, 2)),
        solution=((6, 8), (10, 8), (8, 10), (10, 12), (5, 7)),
    ),
    Puzzle(
        id=14,
        title='Chiếu tứ kết mở #4',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((6, 7, 1), (6, 9, 1), (7, 5, 1), (8, 4, 1), (9, 3, 1), (5, 7, 2), (7, 11, 2), (9, 9, 2)),
        solution=((6, 6), (10, 2), (6, 8), (6, 10), (6, 5)),
    ),
    Puzzle(
        id=15,
        title='Chiếu tứ kết mở #5',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((4, 9, 1), (5, 4, 1), (5, 5, 1), (5, 7, 1), (7, 6, 1), (5, 1, 2), (5, 3, 2), (6, 3, 2), (9, 5, 2)),
        solution=((5, 8), (5, 6), (6, 7), (3, 10), (8, 5)),
    ),
    Puzzle(
        id=16,
        title='Chiếu tứ song sát #1',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((3, 5, 1), (4, 5, 1), (4, 6, 1), (6, 4, 1), (6, 5, 1), (8, 4, 1), (9, 5, 1), (10, 6, 1), (1, 5, 2), (2, 3, 2), (2, 8, 2), (5, 7, 2), (8, 2, 2), (12, 8, 2)),
        solution=((6, 2), (7, 3), (6, 3), (6, 6), (6, 1)),
    ),
    Puzzle(
        id=17,
        title='Chiếu tứ song sát #2',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((7, 9, 1), (8, 9, 1), (10, 9, 1), (10, 10, 1), (11, 11, 1), (12, 11, 1), (12, 13, 1), (12, 14, 1), (5, 8, 2), (5, 9, 2), (6, 10, 2), (7, 11, 2), (8, 8, 2)),
        solution=((12, 12), (12, 10), (9, 9), (11, 9), (13, 13)),
    ),
    Puzzle(
        id=18,
        title='Chiếu tứ song sát #3',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((5, 11, 1), (7, 8, 1), (7, 9, 1), (7, 11, 1), (8, 11, 1), (9, 8, 1), (10, 7, 1), (3, 11, 2), (4, 10, 2), (5, 12, 2), (6, 10, 2), (7, 7, 2), (12, 8, 2)),
        solution=((7, 10), (7, 12), (6, 11), (9, 11), (8, 9)),
    ),
    Puzzle(
        id=19,
        title='Chiếu tứ song sát #4',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((8, 3, 1), (8, 5, 1), (8, 6, 1), (9, 3, 1), (9, 4, 1), (9, 6, 1), (11, 7, 1), (12, 8, 1), (7, 3, 2), (8, 1, 2), (9, 7, 2), (12, 5, 2), (13, 8, 2), (13, 10, 2)),
        solution=((9, 5), (9, 2), (8, 4), (8, 7), (10, 6)),
    ),
    Puzzle(
        id=20,
        title='Chiếu tứ song sát #5',
        description='Đi trước và ép thắng duy nhất sau 5 bước (3 nước của bạn).',
        difficulty='medium',
        target_plies=5,
        initial_moves=((5, 6, 1), (7, 8, 1), (8, 7, 1), (8, 8, 1), (8, 9, 1), (10, 10, 1), (12, 10, 1), (6, 6, 2), (6, 9, 2), (7, 10, 2), (8, 5, 2), (10, 11, 2), (14, 11, 2)),
        solution=((9, 10), (6, 7), (8, 10), (8, 11), (11, 10)),
    ),
    Puzzle(
        id=21,
        title='Liên hoàn 3 nhịp #1',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((1, 4, 1), (1, 6, 1), (3, 7, 1), (4, 7, 1), (4, 8, 1), (6, 6, 1), (7, 5, 1), (2, 2, 2), (3, 3, 2), (5, 5, 2), (6, 7, 2), (8, 4, 2), (9, 6, 2)),
        solution=((5, 7), (3, 9), (1, 7), (2, 7), (1, 5), (1, 8), (1, 3)),
    ),
    Puzzle(
        id=22,
        title='Liên hoàn 3 nhịp #2',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((3, 3, 1), (4, 5, 1), (4, 6, 1), (5, 3, 1), (6, 6, 1), (6, 7, 1), (7, 6, 1), (3, 1, 2), (3, 8, 2), (6, 5, 2), (7, 4, 2), (7, 8, 2), (8, 6, 2)),
        solution=((5, 6), (3, 6), (2, 3), (3, 4), (4, 3), (6, 3), (1, 3)),
    ),
    Puzzle(
        id=23,
        title='Liên hoàn 3 nhịp #3',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((6, 6, 1), (6, 8, 1), (7, 7, 1), (9, 6, 1), (10, 5, 1), (11, 5, 1), (12, 5, 1), (9, 9, 2), (10, 4, 2), (11, 7, 2), (12, 3, 2), (13, 5, 2)),
        solution=((9, 5), (8, 5), (8, 6), (5, 9), (7, 6), (10, 6), (5, 6)),
    ),
    Puzzle(
        id=24,
        title='Liên hoàn 3 nhịp #4',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((8, 3, 1), (8, 5, 1), (9, 2, 1), (9, 5, 1), (10, 1, 1), (10, 6, 1), (10, 8, 1), (5, 6, 2), (6, 6, 2), (7, 2, 2), (10, 2, 2), (11, 5, 2)),
        solution=((6, 5), (7, 4), (10, 5), (7, 5), (10, 7), (10, 9), (10, 4)),
    ),
    Puzzle(
        id=25,
        title='Liên hoàn 3 nhịp #5',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((9, 7, 1), (10, 8, 1), (10, 9, 1), (11, 6, 1), (11, 7, 1), (12, 7, 1), (8, 7, 2), (10, 10, 2), (10, 12, 2), (11, 11, 2), (13, 9, 2)),
        solution=((10, 7), (13, 7), (10, 5), (10, 6), (9, 4), (13, 8), (8, 3)),
    ),
    Puzzle(
        id=26,
        title='Liên hoàn 3 nhịp #6',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((4, 11, 1), (4, 13, 1), (4, 14, 1), (5, 9, 1), (7, 7, 1), (8, 8, 1), (9, 8, 1), (2, 10, 2), (2, 14, 2), (3, 9, 2), (8, 6, 2)),
        solution=((4, 10), (4, 12), (6, 8), (3, 11), (7, 8), (10, 8), (5, 8)),
    ),
    Puzzle(
        id=27,
        title='Song tứ 3 nhịp #1',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((7, 8, 1), (8, 4, 1), (9, 4, 1), (9, 6, 1), (10, 4, 1), (10, 8, 1), (10, 9, 1), (11, 8, 1), (12, 9, 1), (6, 3, 2), (6, 9, 2), (7, 4, 2), (8, 8, 2), (10, 10, 2), (11, 11, 2)),
        solution=((11, 4), (12, 4), (10, 5), (8, 7), (10, 7), (13, 10), (10, 6)),
    ),
    Puzzle(
        id=28,
        title='Song tứ 3 nhịp #2',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((1, 8, 1), (3, 10, 1), (4, 7, 1), (4, 11, 1), (6, 5, 1), (6, 6, 1), (7, 5, 1), (9, 6, 1), (9, 7, 1), (10, 8, 1), (2, 8, 2), (2, 10, 2), (4, 6, 2), (6, 4, 2), (6, 10, 2), (6, 13, 2), (7, 4, 2), (12, 6, 2)),
        solution=((8, 6), (11, 9), (5, 6), (7, 6), (2, 9), (0, 7), (3, 8)),
    ),
    Puzzle(
        id=29,
        title='Song tứ 3 nhịp #3',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((0, 0, 1), (1, 1, 1), (2, 1, 1), (2, 2, 1), (4, 1, 1), (4, 2, 1), (5, 4, 1), (7, 5, 1), (9, 5, 1), (10, 5, 1), (3, 4, 2), (4, 5, 2), (5, 3, 2), (5, 5, 2), (7, 6, 2)),
        solution=((6, 5), (8, 5), (3, 2), (4, 3), (5, 2), (6, 2), (1, 2)),
    ),
    Puzzle(
        id=30,
        title='Song tứ 3 nhịp #4',
        description='Đi trước và ép thắng duy nhất sau 7 bước (4 nước của bạn).',
        difficulty='hard',
        target_plies=7,
        initial_moves=((6, 4, 1), (7, 5, 1), (8, 6, 1), (8, 9, 1), (8, 11, 1), (9, 8, 1), (9, 11, 1), (10, 12, 1), (11, 8, 1), (11, 13, 1), (5, 3, 2), (5, 6, 2), (6, 3, 2), (6, 8, 2), (8, 12, 2), (9, 5, 2), (13, 8, 2)),
        solution=((9, 7), (10, 8), (9, 10), (9, 9), (10, 9), (12, 7), (7, 12)),
    ),
    Puzzle(
        id=31,
        title='Liên hoàn 4 nhịp #1',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((5, 6, 1), (6, 3, 1), (6, 7, 1), (6, 9, 1), (7, 2, 1), (7, 9, 1), (10, 8, 1), (12, 6, 1), (13, 5, 1), (5, 5, 2), (5, 9, 2), (6, 5, 2), (9, 10, 2), (14, 3, 2), (14, 4, 2)),
        solution=((9, 9), (11, 7), (8, 9), (10, 9), (4, 5), (7, 8), (5, 4), (8, 1), (3, 6)),
    ),
    Puzzle(
        id=32,
        title='Liên hoàn 4 nhịp #2',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((4, 9, 1), (4, 11, 1), (5, 12, 1), (6, 7, 1), (8, 6, 1), (9, 2, 1), (9, 3, 1), (9, 5, 1), (10, 6, 1), (2, 11, 2), (3, 13, 2), (6, 11, 2), (9, 7, 2), (11, 1, 2), (11, 6, 2)),
        solution=((9, 6), (9, 4), (7, 6), (6, 6), (3, 10), (5, 8), (2, 9), (6, 13), (1, 8)),
    ),
    Puzzle(
        id=33,
        title='Liên hoàn 4 nhịp #3',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((0, 11, 1), (2, 9, 1), (3, 7, 1), (3, 8, 1), (5, 7, 1), (7, 6, 1), (9, 2, 1), (9, 4, 1), (12, 5, 1), (5, 8, 2), (7, 7, 2), (12, 3, 2), (12, 8, 2), (14, 6, 2)),
        solution=((4, 7), (1, 10), (6, 7), (2, 7), (10, 3), (8, 5), (11, 4), (13, 6), (8, 1)),
    ),
    Puzzle(
        id=34,
        title='Liên hoàn 4 nhịp #4',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((2, 6, 1), (2, 7, 1), (4, 7, 1), (4, 8, 1), (5, 11, 1), (5, 12, 1), (6, 9, 1), (7, 8, 1), (9, 6, 1), (3, 7, 2), (4, 6, 2), (5, 8, 2), (6, 10, 2), (8, 9, 2), (10, 5, 2), (11, 6, 2)),
        solution=((5, 10), (8, 7), (4, 11), (3, 12), (4, 9), (4, 10), (3, 8), (1, 6), (6, 11)),
    ),
    Puzzle(
        id=35,
        title='Liên hoàn 4 nhịp #5',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((5, 5, 1), (7, 3, 1), (8, 6, 1), (9, 3, 1), (11, 5, 1), (11, 6, 1), (13, 3, 1), (14, 2, 1), (7, 6, 2), (13, 0, 2), (13, 2, 2), (13, 7, 2), (14, 4, 2)),
        solution=((10, 6), (12, 4), (12, 6), (9, 6), (8, 2), (10, 4), (6, 4), (9, 1), (4, 6)),
    ),
    Puzzle(
        id=36,
        title='Liên hoàn 4 nhịp #6',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((4, 2, 1), (4, 3, 1), (4, 5, 1), (5, 6, 1), (7, 6, 1), (7, 7, 1), (9, 9, 1), (10, 7, 1), (10, 9, 1), (3, 0, 2), (4, 1, 2), (5, 3, 2), (8, 6, 2), (9, 7, 2), (11, 11, 2)),
        solution=((4, 6), (4, 4), (6, 6), (3, 6), (10, 10), (8, 8), (10, 8), (10, 11), (10, 6)),
    ),
    Puzzle(
        id=37,
        title='Tuyệt sát 4 nhịp #1',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((5, 3, 1), (5, 4, 1), (5, 5, 1), (5, 11, 1), (6, 10, 1), (7, 6, 1), (7, 8, 1), (8, 6, 1), (8, 8, 1), (10, 10, 1), (2, 4, 2), (4, 6, 2), (4, 12, 2), (5, 1, 2), (7, 11, 2), (8, 4, 2), (9, 6, 2), (11, 11, 2)),
        solution=((9, 7), (7, 9), (7, 5), (6, 4), (10, 8), (11, 9), (9, 8), (6, 8), (11, 8)),
    ),
    Puzzle(
        id=38,
        title='Tuyệt sát 4 nhịp #2',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((4, 7, 1), (4, 10, 1), (4, 11, 1), (4, 13, 1), (5, 10, 1), (6, 5, 1), (6, 11, 1), (9, 3, 1), (9, 4, 1), (11, 4, 1), (11, 5, 1), (12, 6, 1), (3, 5, 2), (4, 8, 2), (7, 7, 2), (7, 10, 2), (7, 12, 2), (8, 3, 2), (12, 4, 2), (14, 8, 2)),
        solution=((4, 9), (4, 12), (3, 8), (2, 7), (7, 4), (5, 6), (10, 4), (8, 2), (8, 4)),
    ),
    Puzzle(
        id=39,
        title='Tuyệt sát 4 nhịp #3',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((3, 12, 1), (4, 11, 1), (5, 10, 1), (6, 7, 1), (6, 8, 1), (8, 4, 1), (9, 3, 1), (10, 4, 1), (10, 5, 1), (11, 3, 1), (12, 3, 1), (2, 13, 2), (5, 7, 2), (6, 10, 2), (7, 3, 2), (10, 6, 2), (10, 7, 2), (12, 0, 2), (14, 2, 2)),
        solution=((6, 9), (7, 8), (6, 6), (6, 5), (10, 2), (7, 5), (10, 3), (13, 3), (10, 1)),
    ),
    Puzzle(
        id=40,
        title='Tuyệt sát 4 nhịp #4',
        description='Đi trước và ép thắng duy nhất sau 9 bước (5 nước của bạn).',
        difficulty='expert',
        target_plies=9,
        initial_moves=((5, 3, 1), (5, 6, 1), (6, 4, 1), (6, 6, 1), (7, 2, 1), (7, 4, 1), (7, 7, 1), (8, 8, 1), (8, 9, 1), (9, 8, 1), (10, 5, 1), (10, 7, 1), (4, 4, 2), (4, 8, 2), (5, 7, 2), (6, 5, 2), (6, 11, 2), (11, 9, 2), (12, 7, 2)),
        solution=((5, 5), (9, 9), (5, 4), (5, 2), (9, 4), (8, 4), (11, 6), (12, 5), (8, 3)),
    ),
)

TOTAL_PUZZLES = len(PUZZLES)
_PUZZLE_BY_ID: dict[int, Puzzle] = {puzzle.id: puzzle for puzzle in PUZZLES}


def get_puzzles() -> tuple[Puzzle, ...]:
    """Trả về toàn bộ 40 màn giải đố theo thứ tự tăng dần."""
    return PUZZLES


def get_puzzle(puzzle_id: int) -> Puzzle:
    """Lấy màn giải đố theo ``id`` (từ 1 đến 40)."""
    puzzle = _PUZZLE_BY_ID.get(puzzle_id)
    if puzzle is None:
        raise ValueError(f"Puzzle id must be between 1 and {TOTAL_PUZZLES}.")
    return puzzle


def get_puzzles_by_difficulty(difficulty: str) -> tuple[Puzzle, ...]:
    """Lọc danh sách màn giải đố theo mức độ: ``easy``, ``medium``, ``hard``, ``expert``."""
    if difficulty not in DIFFICULTY_LEVELS:
        raise ValueError(
            f"difficulty must be one of {DIFFICULTY_LEVELS}, got {difficulty!r}."
        )
    return tuple(puzzle for puzzle in PUZZLES if puzzle.difficulty == difficulty)


def get_puzzles_by_plies(target_plies: int) -> tuple[Puzzle, ...]:
    """Lọc danh sách màn giải đố theo số bước thắng (3, 5, 7 hoặc 9)."""
    if target_plies not in TARGET_PLIES_TIERS:
        raise ValueError(
            f"target_plies must be one of {TARGET_PLIES_TIERS}, got {target_plies!r}."
        )
    return tuple(puzzle for puzzle in PUZZLES if puzzle.target_plies == target_plies)


def get_next_puzzle(puzzle_id: int) -> Puzzle | None:
    """Trả về màn kế tiếp theo thứ tự tăng dần, hoặc ``None`` nếu đã là màn cuối."""
    if puzzle_id not in _PUZZLE_BY_ID:
        raise ValueError(f"Puzzle id must be between 1 and {TOTAL_PUZZLES}.")
    return _PUZZLE_BY_ID.get(puzzle_id + 1)


def create_puzzle_board(puzzle_id: int) -> Board:
    """Tạo bàn cờ ``Board`` đã đặt sẵn thế cờ của màn ``puzzle_id``."""
    return get_puzzle(puzzle_id).build_board()


class PuzzleSession:
    """Quản lý lượt chơi cho một màn giải đố theo đáp án tuyến tính duy nhất."""

    def __init__(self, puzzle: Puzzle) -> None:
        self.puzzle = puzzle
        self._board = puzzle.build_board()
        self._step = 0
        self._status = "playing"
        self._winning_cells: list[Coord] = []
        self._turn_history: list[int] = []

    @property
    def board(self) -> list[list[str | int]]:
        """Trả về bản sao ma trận bàn cờ hiện tại."""
        return self._board.get_board()

    @property
    def board_model(self) -> Board:
        """Trả về đối tượng ``Board`` hiện tại của phiên giải đố."""
        return self._board

    @property
    def status(self) -> str:
        """Trạng thái hiện tại: ``playing``, ``solved`` hoặc ``failed``."""
        return self._status

    @property
    def plies_used(self) -> int:
        """Tổng số bước (cả người chơi và AI) đã đi trong màn hiện tại."""
        return sum(self._turn_history)

    @property
    def plies_remaining(self) -> int:
        """Tổng số bước còn lại để hoàn thành màn giải đố."""
        return max(0, self.puzzle.target_plies - self.plies_used)

    @property
    def player_moves_used(self) -> int:
        """Số nước người chơi đã đi."""
        return len(self._turn_history)

    @property
    def player_moves_remaining(self) -> int:
        """Số nước còn lại của người chơi."""
        return max(0, self.puzzle.max_player_moves - self.player_moves_used)

    @property
    def winning_cells(self) -> list[Coord]:
        """Danh sách tọa độ chuỗi thắng khi đã giải xong; rỗng nếu chưa thắng."""
        return list(self._winning_cells)

    @property
    def last_move(self) -> MoveRecord | None:
        """Trả về nước đi gần nhất ``(row, col, player)``."""
        return self._board.get_last_move()

    def get_hint(self) -> Coord | None:
        """Trả về tọa độ gợi ý cho nước kế tiếp của người chơi, hoặc ``None`` nếu đã kết thúc."""
        if self._status != "playing" or self._step >= len(self.puzzle.solution):
            return None
        return self.puzzle.solution[self._step]

    def make_move(self, row: int, col: int) -> dict[str, object]:
        """Đặt nước đi của người chơi, so khớp đáp án duy nhất và tự động đáp trả nước AI.

        Trả về dict gồm:
        - ``accepted``: ``True`` nếu ô hợp lệ và phiên đang chơi.
        - ``correct``: ``True`` nếu nước đi khớp đáp án duy nhất.
        - ``status``: ``playing``, ``solved`` hoặc ``failed``.
        - ``player_move``: ``(row, col)`` hoặc ``None``.
        - ``ai_move``: ``(row, col)`` nước đỡ bắt buộc của AI hoặc ``None``.
        - ``winning_cells``: tọa độ chuỗi thắng nếu ``status == "solved"``.
        """
        if self._status != "playing" or not self._board.is_valid_move(row, col):
            return {
                "accepted": False,
                "correct": False,
                "status": self._status,
                "player_move": None,
                "ai_move": None,
                "winning_cells": list(self._winning_cells),
            }

        expected_move = self.puzzle.solution[self._step]
        self._board.place_move(row, col, self.puzzle.player_to_move)

        if (row, col) != expected_move:
            self._turn_history.append(1)
            self._status = "failed"
            return {
                "accepted": True,
                "correct": False,
                "status": self._status,
                "player_move": (row, col),
                "ai_move": None,
                "winning_cells": [],
            }

        self._step += 1
        if check_win(
            self._board.grid,
            row,
            col,
            self.puzzle.player_to_move,
            win_length=self.puzzle.win_length,
            block_both_ends=self.puzzle.block_both_ends,
        ):
            self._turn_history.append(1)
            self._status = "solved"
            self._winning_cells = get_winning_cells(
                self._board.grid,
                row,
                col,
                self.puzzle.player_to_move,
                win_length=self.puzzle.win_length,
                block_both_ends=self.puzzle.block_both_ends,
            )
            return {
                "accepted": True,
                "correct": True,
                "status": self._status,
                "player_move": (row, col),
                "ai_move": None,
                "winning_cells": list(self._winning_cells),
            }

        if self._step >= len(self.puzzle.solution):
            self._turn_history.append(1)
            self._status = "failed"
            return {
                "accepted": True,
                "correct": False,
                "status": self._status,
                "player_move": (row, col),
                "ai_move": None,
                "winning_cells": [],
            }

        ai_row, ai_col = self.puzzle.solution[self._step]
        if not self._board.place_move(ai_row, ai_col, self.puzzle.opponent):
            raise RuntimeError(
                f"Invalid AI response {(ai_row, ai_col)} in puzzle {self.puzzle.id}."
            )
        self._step += 1
        self._turn_history.append(2)

        return {
            "accepted": True,
            "correct": True,
            "status": self._status,
            "player_move": (row, col),
            "ai_move": (ai_row, ai_col),
            "winning_cells": [],
        }

    def undo(self) -> bool:
        """Hoàn tác lượt đi gần nhất của người chơi (kèm nước AI đáp trả nếu có)."""
        if not self._turn_history:
            return False

        plies_to_undo = self._turn_history.pop()
        for _ in range(plies_to_undo):
            self._board.undo_move()

        if self._status == "failed":
            # Nước sai không làm tăng _step nên không trừ _step.
            self._status = "playing"
        else:
            self._step -= plies_to_undo
            self._status = "playing"
            self._winning_cells = []

        return True

    def reset(self) -> None:
        """Đưa màn giải đố về trạng thái ban đầu."""
        self._board = self.puzzle.build_board()
        self._step = 0
        self._status = "playing"
        self._winning_cells = []
        self._turn_history.clear()
