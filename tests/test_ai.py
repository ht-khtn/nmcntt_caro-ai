
import copy
import unittest

from ai.Public import Minimax


class MinimaxTests(unittest.TestCase):
    def setUp(self):
        self.ai = Minimax(Computer=2, Player=1, win_length=3)

    def assert_legal_move(self, board, move):
        self.assertIsNotNone(move)
        self.assertIsInstance(move, tuple)
        self.assertEqual(len(move), 2)

        row, col = move

        self.assertTrue(0 <= row < len(board))
        self.assertTrue(0 <= col < len(board[row]))
        self.assertEqual(board[row][col], "-")

    # Immediate winning moves

    def test_takes_immediate_horizontal_winning_move(self):
        board = [
            [2, 2, "-"],
            [1, 1, 2],
            [2, 1, 1],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 2))

    def test_takes_immediate_vertical_winning_move(self):
        board = [
            [2, 1, "-"],
            [2, "-", "-"],
            ["-", "-", "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (2, 0))

    def test_takes_main_diagonal_winning_move(self):
        board = [
            [2, 1, 1],
            [1, 2, "-"],
            [1, "-", "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (2, 2))

    def test_takes_anti_diagonal_winning_move(self):
        board = [
            [1, "-", 2],
            ["-", 2, "-"],
            ["-", "-", "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (2, 0))

    # Blocking opponent's winning moves

    def test_blocks_players_immediate_horizontal_win(self):
        board = [
            [1, 1, "-"],
            [2, 2, 1],
            [2, 1, "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 2))

    def test_blocks_players_immediate_vertical_win(self):
        board = [
            [1, 2, "-"],
            [1, "-", "-"],
            ["-", "-", "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (2, 0))

    def test_blocks_players_main_diagonal_win(self):
        board = [
            [1, 2, "-"],
            [2, 1, "-"],
            ["-", 2, "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (2, 2))

    def test_blocks_players_anti_diagonal_win(self):
        board = [
            [2, "-", 1],
            ["-", 1, 2],
            ["-", 2, "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (2, 0))

    # Decision-making

    def test_prioritizes_own_win_over_blocking_opponent(self):
        board = [
            [2, 2, "-"],
            [1, 1, "-"],
            [1, 2, 1],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 2))

    # Board validation

    def test_returns_legal_move_on_empty_board(self):
        board = [
            ["-", "-", "-"],
            ["-", "-", "-"],
            ["-", "-", "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assert_legal_move(board, move)

    def test_does_not_modify_board(self):
        board = [
            [1, 2, "-"],
            ["-", 1, "-"],
            ["-", "-", 2],
        ]

        original_board = copy.deepcopy(board)

        move = self.ai.AI_choosen_minimax(board)

        self.assert_legal_move(board, move)
        self.assertEqual(board, original_board)

    def test_returns_none_when_board_is_full(self):
        board = [
            [1, 2, 1],
            [2, 1, 2],
            [2, 1, 2],
        ]

        self.assertIsNone(self.ai.AI_choosen_minimax(board))

    
    # 6x6 board helper (win_length = 5)

    def make_6x6_case(self, line_player, line_cells, target):
        
        board: list[list[int | str]] = [
            [
                1 if (row + col + col // 2) % 2 == 0 else 2
                for col in range(6)
            ]
            for row in range(6)
        ]

        board = [
            [
                1 if (row + col + col // 2) % 2 == 0 else 2
                for col in range(6)
            ]
            for row in range(6)
        ]

        for row, col in line_cells:
            board[row][col] = line_player

        board[target[0]][target[1]] = "-"
        board[5][5] = "-"

        ai = Minimax(Computer=2, Player=1, win_length=5)

        return ai, board

    # 6x6: Immediate winning moves (5 in a row)

    def test_6x6_takes_horizontal_winning_move(self):
        ai, board = self.make_6x6_case(
            2,
            [(0, 0), (0, 1), (0, 2), (0, 3)],
            (0, 4)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 4))

    def test_6x6_takes_vertical_winning_move(self):
        ai, board = self.make_6x6_case(
            2,
            [(0, 0), (1, 0), (2, 0), (3, 0)],
            (4, 0)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (4, 0))

    def test_6x6_takes_main_diagonal_winning_move(self):
        ai, board = self.make_6x6_case(
            2,
            [(0, 0), (1, 1), (2, 2), (3, 3)],
            (4, 4)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (4, 4))

    def test_6x6_takes_anti_diagonal_winning_move(self):
        ai, board = self.make_6x6_case(
            2,
            [(0, 4), (1, 3), (2, 2), (3, 1)],
            (4, 0)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (4, 0))

    # 6x6: Blocking opponent's winning moves (5 in a row)

    def test_6x6_blocks_horizontal_winning_move(self):
        ai, board = self.make_6x6_case(
            1,
            [(0, 0), (0, 1), (0, 2), (0, 3)],
            (0, 4)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 4))

    def test_6x6_blocks_vertical_winning_move(self):
        ai, board = self.make_6x6_case(
            1,
            [(0, 0), (1, 0), (2, 0), (3, 0)],
            (4, 0)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (4, 0))

    def test_6x6_blocks_main_diagonal_winning_move(self):
        ai, board = self.make_6x6_case(
            1,
            [(0, 0), (1, 1), (2, 2), (3, 3)],
            (4, 4)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (4, 4))

    def test_6x6_blocks_anti_diagonal_winning_move(self):
        ai, board = self.make_6x6_case(
            1,
            [(0, 4), (1, 3), (2, 2), (3, 1)],
            (4, 0)
        )

        move = ai.AI_choosen_minimax(board)

        self.assertEqual(move, (4, 0))



if __name__ == "__main__":
    unittest.main()
