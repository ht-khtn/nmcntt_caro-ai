import copy
import unittest

from ai.Public import Minimax


class MinimaxTests(unittest.TestCase):
    def setUp(self):
        self.ai = Minimax(Computer=2, Player=1, win_length=3)

    def test_takes_immediate_winning_move_without_changing_board(self):
        board = [
            [2, 2, "-"],
            [1, 1, 2],
            [2, 1, 1],
        ]
        original_board = copy.deepcopy(board)

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 2))
        self.assertEqual(board, original_board)

    def test_blocks_players_immediate_win(self):
        board = [
            [1, 1, "-"],
            [2, 2, 1],
            [2, 1, "-"],
        ]

        move = self.ai.AI_choosen_minimax(board)

        self.assertEqual(move, (0, 2))

    def test_returns_none_when_board_is_full(self):
        board = [
            [1, 2, 1],
            [2, 1, 2],
            [2, 1, 2],
        ]

        self.assertIsNone(self.ai.AI_choosen_minimax(board))


if __name__ == "__main__":
    unittest.main()
