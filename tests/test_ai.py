
import copy
import random
import unittest

from ai.Algorithm import Count, Evaluate
from ai.Public import Minimax
from game import has_won, is_full


# ============================================================
# KIỂM THỬ ĐẾM CHUỖI QUÂN
# ============================================================
Board = list[list[int | str]]

class CountTests(unittest.TestCase):
    def setUp(self):
        self.counter = Count()

    def test_count_line_forward(self):
        board = [[2, 2, 2, 1, "-"]]

        result = self.counter.count_line(
            board, 0, 0, 2, 0, 1
        )

        self.assertEqual(result, 3)

    def test_count_line_backward(self):
        board = [[2, 2, 2, 1, "-"]]

        result = self.counter.count_line(
            board, 0, 2, 2, 0, -1
        )

        self.assertEqual(result, 3)

    def test_count_line_stops_at_opponent(self):
        board = [[2, 2, 1, 2, "-"]]

        result = self.counter.count_line(
            board, 0, 0, 2, 0, 1
        )

        self.assertEqual(result, 2)

    def test_count_both_directions(self):
        board = [["-", 2, 2, 2, 2, "-"]]

        result = self.counter.count_both_directions(
            board, 0, 2, 2, 0, 1
        )

        self.assertEqual(result, 4)

    def test_count_both_directions_diagonal(self):
        board = [
            [2, "-", "-", "-"],
            ["-", 2, "-", "-"],
            ["-", "-", 2, "-"],
            ["-", "-", "-", 2],
        ]

        result = self.counter.count_both_directions(
            board, 1, 1, 2, 1, 1
        )

        self.assertEqual(result, 4)

    def test_count_open_ends_two_open(self):
        board = [["-", 2, 2, "-"]]

        result = self.counter.count_open_and_end(
            board, 0, 1, 2, 0, 1
        )

        self.assertEqual(result, 2)

    def test_count_open_ends_one_open(self):
        board = [[2, 2, "-", 1]]

        result = self.counter.count_open_and_end(
            board, 0, 0, 2, 0, 1
        )

        self.assertEqual(result, 1)

    def test_count_open_ends_both_blocked(self):
        board = [[1, 2, 2, 1]]

        result = self.counter.count_open_and_end(
            board, 0, 1, 2, 0, 1
        )

        self.assertEqual(result, 0)


# ============================================================
# KIỂM THỬ CÁC QUY TẮC CỦA VÁN CỜ
# ============================================================

class GameRuleTests(unittest.TestCase):
    def test_detects_win_in_all_four_directions(self):
        board: Board = [["-" for _ in range(6)] for _ in range(6)]
        cases = {
            "horizontal": [
                (0, 0), (0, 1), (0, 2), (0, 3), (0, 4)
            ],
            "vertical": [
                (0, 0), (1, 0), (2, 0), (3, 0), (4, 0)
            ],
            "main_diagonal": [
                (0, 0), (1, 1), (2, 2), (3, 3), (4, 4)
            ],
            "anti_diagonal": [
                (0, 4), (1, 3), (2, 2), (3, 1), (4, 0)
            ],
        }

        for direction, cells in cases.items():
            with self.subTest(direction=direction):
                board = [["-" for _ in range(6)] for _ in range(6)]

                for row, col in cells:
                    board[row][col] = 2

                self.assertTrue(
                    has_won(board, 2, 5)
                )

    def test_does_not_detect_four_consecutive_stones(self):
        board = [
            [2, 2, 2, 2, "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
        ]

        self.assertFalse(has_won(board, 2, 5))

    def test_does_not_detect_broken_line(self):
        board = [
            [2, 2, 1, 2, 2, "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
        ]

        self.assertFalse(has_won(board, 2, 5))

    def test_detects_more_than_five_consecutive_stones(self):
        board = [
            [2, 2, 2, 2, 2, 2],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
            ["-", "-", "-", "-", "-", "-"],
        ]

        self.assertTrue(has_won(board, 2, 5))

    def test_detects_win_on_10x10_board(self):
        board: Board = [["-" for _ in range(10)] for _ in range(10)]
        board = [["-" for _ in range(10)] for _ in range(10)]

        for i in range(5):
            board[2 + i][7 - i] = 1

        self.assertTrue(has_won(board, 1, 5))

    def test_detects_full_board(self):
        board = [
            [1, 2, 1],
            [2, 1, 2],
            [1, 2, 1],
        ]

        self.assertTrue(is_full(board))

    def test_detects_board_with_empty_cell(self):
        board = [
            [1, 2, 1],
            [2, 1, 2],
            [1, 2, "-"],
        ]

        self.assertFalse(is_full(board))


# ============================================================
# KIỂM THỬ CÁCH ĐÁNH GIÁ THẾ CỜ
# ============================================================

class EvaluateTests(unittest.TestCase):
    def setUp(self):
        self.evaluator = Evaluate(
            Computer=2,
            Player=1,
            win_length=3
        )

    def test_computer_win_returns_positive_score(self):
        board = [
            [2, 2, 2],
            [1, "-", "-"],
            ["-", "-", "-"],
        ]

        self.assertEqual(
            self.evaluator.evaluate_board(board),
            1000000
        )

    def test_player_win_returns_negative_score(self):
        board = [
            [1, 1, 1],
            [2, "-", "-"],
            ["-", "-", "-"],
        ]

        self.assertEqual(
            self.evaluator.evaluate_board(board),
            -1000000
        )

    def test_draw_returns_zero(self):
        board = [
            [1, 2, 1],
            [1, 2, 2],
            [2, 1, 1],
        ]

        self.assertEqual(
            self.evaluator.evaluate_board(board),
            0
        )

    def test_ongoing_game_returns_none(self):
        board = [
            ["-", "-", "-"],
            ["-", "-", "-"],
            ["-", "-", "-"],
        ]

        self.assertIsNone(
            self.evaluator.evaluate_board(board)
        )

    def test_empty_board_has_zero_heuristic_score(self):
        board = [
            ["-", "-", "-"],
            ["-", "-", "-"],
            ["-", "-", "-"],
        ]

        self.assertEqual(
            self.evaluator.evaluate_position(board, 2),
            0
        )

    def test_single_stone_has_positive_score(self):
        board = [
            ["-", "-", "-"],
            ["-", 2, "-"],
            ["-", "-", "-"],
        ]

        self.assertGreater(
            self.evaluator.evaluate_position(board, 2),
            0
        )

    def test_longer_line_has_higher_score(self):
        def create_board(line_length):
            board: Board = [["-" for _ in range(6)] for _ in range(6)]
            board = [["-" for _ in range(6)] for _ in range(6)]

            for col in range(1, line_length + 1):
                board[2][col] = 2

            return board

        short_board = create_board(2)
        long_board = create_board(3)

        short_score = self.evaluator.evaluate_position(
            short_board, 2
        )

        long_score = self.evaluator.evaluate_position(
            long_board, 2
        )

        self.assertGreater(long_score, short_score)

    def test_evaluate_move_detects_immediate_win(self):
        board = [
            [2, 2, "-"],
            [1, 1, "-"],
            ["-", "-", "-"],
        ]

        score = self.evaluator.evaluate_move(
            board, 0, 2, 2
        )

        self.assertEqual(score, 1000000000000000)

    def test_evaluate_move_returns_positive_score(self):
        board = [
            ["-", "-", "-"],
            ["-", "-", "-"],
            ["-", "-", "-"],
        ]

        score = self.evaluator.evaluate_move(
            board, 1, 1, 2
        )

        self.assertGreater(score, 0)
        self.assertLess(score, 1000000000000000)

    def test_evaluate_move_does_not_modify_board(self):
        board = [
            [2, 2, "-"],
            [1, 1, "-"],
            ["-", "-", "-"],
        ]

        original_board = copy.deepcopy(board)

        self.evaluator.evaluate_move(board, 0, 2, 2)

        self.assertEqual(board, original_board)


# ============================================================
# KIỂM THỬ THUẬT TOÁN MINIMAX
# ============================================================

class MinimaxTests(unittest.TestCase):
    def setUp(self):
        self.ai = Minimax(
            Computer=2,
            Player=1,
            win_length=3
        )

    def assert_legal_move(self, board, move):
        self.assertIsNotNone(move)
        self.assertIsInstance(move, tuple)
        self.assertEqual(len(move), 2)

        row, col = move

        self.assertTrue(0 <= row < len(board))
        self.assertTrue(0 <= col < len(board[row]))
        self.assertEqual(board[row][col], "-")

    def find_immediate_winning_moves(self, board, symbol, win_length):
        winning_moves = set()

        for row in range(len(board)):
            for col in range(len(board[row])):
                if board[row][col] != "-":
                    continue

                candidate = copy.deepcopy(board)
                candidate[row][col] = symbol

                if has_won(candidate, symbol, win_length):
                    winning_moves.add((row, col))

        return winning_moves

    # --------------------------------------------------------
    # Kiểm tra AI có chọn nước thắng ngay trên bàn cờ 3 x 3.
    # --------------------------------------------------------

    def test_takes_immediate_win_in_all_four_directions(self):
        cases = {
            "horizontal": (
                [
                    [2, 2, "-"],
                    [1, 1, 2],
                    [2, 1, 1],
                ],
                (0, 2),
            ),

            "vertical": (
                [
                    [2, 1, "-"],
                    [2, "-", "-"],
                    ["-", "-", "-"],
                ],
                (2, 0),
            ),

            "main_diagonal": (
                [
                    [2, 1, 1],
                    [1, 2, "-"],
                    [1, "-", "-"],
                ],
                (2, 2),
            ),

            "anti_diagonal": (
                [
                    [1, "-", 2],
                    ["-", 2, "-"],
                    ["-", "-", "-"],
                ],
                (2, 0),
            ),
        }

        for direction, (board, expected_move) in cases.items():
            with self.subTest(direction=direction):
                self.assertEqual(
                    self.find_immediate_winning_moves(
                        board, 2, 3
                    ),
                    {expected_move}
                )

                move = self.ai.choose_move(board)

                if move is None:
                    self.fail("AI returned None despite available moves")

                self.assertEqual(move, expected_move)

                result_board = copy.deepcopy(board)
                result_board[move[0]][move[1]] = 2

                self.assertTrue(
                    has_won(result_board, 2, 3)
                )

    # --------------------------------------------------------
    # Kiểm tra AI có chặn được nước thắng ngay của đối thủ trên bàn 3 x 3.
    # --------------------------------------------------------

    def test_blocks_unique_immediate_threat_in_all_directions(self):
        base_board = [
            [1, 1, 2],
            [1, "-", "-"],
            ["-", 2, "-"],
        ]

        for rotation in range(4):
            board = copy.deepcopy(base_board)

            for _ in range(rotation):
                board = [
                    list(row)
                    for row in zip(*board[::-1])
                ]

            with self.subTest(rotation=rotation):
                threats = self.find_immediate_winning_moves(
                    board, 1, 3
                )

                self.assertEqual(len(threats), 1)

                self.assertEqual(
                    self.find_immediate_winning_moves(
                        board, 2, 3
                    ),
                    set()
                )

                expected_move = next(iter(threats))

                move = self.ai.choose_move(board)

                if move is None:
                    self.fail("AI returned None despite available moves")

                self.assertEqual(move, expected_move)

                result_board = copy.deepcopy(board)
                result_board[move[0]][move[1]] = 2

                self.assertEqual(
                    self.find_immediate_winning_moves(
                        result_board, 1, 3
                    ),
                    set()
                )

    # --------------------------------------------------------
    # Kiểm tra khả năng lựa chọn nước đi giữa nhiều phương án.
    # --------------------------------------------------------

    def test_prioritizes_own_immediate_win_over_blocking(self):
        board = [
            [2, 2, "-"],
            [1, 1, "-"],
            [1, 2, 1],
        ]

        self.assertEqual(
            self.find_immediate_winning_moves(board, 2, 3),
            {(0, 2)}
        )

        move = self.ai.choose_move(board)

        self.assertEqual(move, (0, 2))

    def test_returns_legal_move_on_empty_board(self):
        board = [
            ["-", "-", "-"],
            ["-", "-", "-"],
            ["-", "-", "-"],
        ]

        move = self.ai.choose_move(board)

        self.assert_legal_move(board, move)

    def test_does_not_modify_original_board(self):
        board = [
            [1, 2, "-"],
            ["-", 1, "-"],
            ["-", "-", 2],
        ]

        original_board = copy.deepcopy(board)

        move = self.ai.choose_move(board)

        self.assert_legal_move(board, move)
        self.assertEqual(board, original_board)

    def test_returns_none_when_board_is_full(self):
        board = [
            [1, 2, 1],
            [1, 2, 2],
            [2, 1, 1],
        ]

        self.assertFalse(has_won(board, 1, 3))
        self.assertFalse(has_won(board, 2, 3))

        self.assertIsNone(
            self.ai.choose_move(board)
        )

    def test_chooses_only_remaining_empty_cell(self):
        board = [
            [1, 2, 1],
            [1, 2, 2],
            [2, 1, "-"],
        ]

        move = self.ai.choose_move(board)

        self.assertEqual(move, (2, 2))

    def test_minimax_returns_correct_terminal_scores(self):
        computer_win = [
            [2, 2, 2],
            [1, "-", "-"],
            ["-", "-", "-"],
        ]

        player_win = [
            [1, 1, 1],
            [2, "-", "-"],
            ["-", "-", "-"],
        ]

        self.assertEqual(
            self.ai.minimax(
                computer_win, 0, True,
                -float("inf"), float("inf")
            ),
            1000000
        )

        self.assertEqual(
            self.ai.minimax(
                player_win, 0, True,
                -float("inf"), float("inf")
            ),
            -1000000
        )

    # --------------------------------------------------------
    # Tạo dữ liệu kiểm thử bàn cờ 6 x 6 với điều kiện thắng là 5 quân.
    # --------------------------------------------------------

    def make_6x6_case(self, line_player, direction):
        cases = {
            "horizontal": (
                [(1, c) for c in range(4)],
                (1, 4),
                (0, 0),
            ),

            "vertical": (
                [(r, 1) for r in range(4)],
                (4, 1),
                (0, 0),
            ),

            "main_diagonal": (
                [(i, i) for i in range(1, 5)],
                (5, 5),
                (0, 1),
            ),

            "anti_diagonal": (
                [(i, 5 - i) for i in range(1, 5)],
                (5, 0),
                (0, 0),
            ),
        }

        line_cells, target, decoy = cases[direction]

        for seed in range(1000):
            rng = random.Random(seed)

            board: list[list[int | str]] = [
                [
                    rng.choice((1, 2))
                    for _ in range(6)
                ]
                for _ in range(6)
            ]

            for row, col in line_cells:
                board[row][col] = line_player

            board[target[0]][target[1]] = "-"
            board[decoy[0]][decoy[1]] = "-"

            if has_won(board, 1, 5):
                continue

            if has_won(board, 2, 5):
                continue

            if self.find_immediate_winning_moves(
                board, line_player, 5
            ) != {target}:
                continue

            if self.find_immediate_winning_moves(
                board, 3 - line_player, 5
            ):
                continue

            return Minimax(2, 1, 5), board, target

        self.fail(
            f"Could not generate a valid 6x6 case: {direction}"
        )

    # --------------------------------------------------------
    # Kiểm tra nước thắng ngay trên bàn cờ 6 x 6.
    # --------------------------------------------------------

    def test_6x6_takes_immediate_win_in_all_four_directions(self):
        directions = [
            "horizontal",
            "vertical",
            "main_diagonal",
            "anti_diagonal",
        ]

        for direction in directions:
            with self.subTest(direction=direction):
                ai, board, target = self.make_6x6_case(
                    2, direction
                )

                move = ai.choose_move(board)

                if move is None:
                    self.fail("AI returned None despite available moves")

                self.assertEqual(move, target)

                result_board = copy.deepcopy(board)
                result_board[move[0]][move[1]] = 2

                self.assertTrue(
                    has_won(result_board, 2, 5)
                )

    # --------------------------------------------------------
    # Kiểm tra khả năng chặn nước thắng của đối thủ trên bàn 6 x 6.
    # --------------------------------------------------------

    def test_6x6_blocks_immediate_threat_in_all_four_directions(self):
        directions = [
            "horizontal",
            "vertical",
            "main_diagonal",
            "anti_diagonal",
        ]

        for direction in directions:
            with self.subTest(direction=direction):
                ai, board, target = self.make_6x6_case(
                    1, direction
                )

                self.assertEqual(
                    self.find_immediate_winning_moves(
                        board, 1, 5
                    ),
                    {target}
                )

                move = ai.choose_move(board)

                if move is None:
                    self.fail("AI returned None despite available moves")

                self.assertEqual(move, target)

                result_board = copy.deepcopy(board)
                result_board[move[0]][move[1]] = 2

                self.assertEqual(
                    self.find_immediate_winning_moves(
                        result_board, 1, 5
                    ),
                    set()
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
