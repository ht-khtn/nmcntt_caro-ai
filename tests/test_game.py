import unittest

from game import (
    EMPTY,
    PLAYER_AI,
    PLAYER_HUMAN,
    Board,
    check_win,
    get_winning_cells,
    is_full,
)


class TestBoard(unittest.TestCase):
    def test_initial_board_state(self):
        board = Board(size=5)
        self.assertEqual(len(board.grid), 5)
        self.assertEqual(len(board.grid[0]), 5)
        self.assertTrue(all(cell == EMPTY for row in board.grid for cell in row))
        self.assertFalse(board.is_full())
        self.assertIsNone(board.get_last_move())

    def test_invalid_board_size(self):
        with self.assertRaises(ValueError):
            Board(size=0)

    def test_place_move_and_validation(self):
        board = Board(size=5)
        self.assertTrue(board.is_valid_move(2, 3))
        self.assertTrue(board.place_move(2, 3, PLAYER_HUMAN))
        self.assertEqual(board.grid[2][3], PLAYER_HUMAN)
        self.assertEqual(board.get_last_move(), (2, 3, PLAYER_HUMAN))

        # Từ chối ô đã có quân và tọa độ nằm ngoài phạm vi của bàn cờ.
        self.assertFalse(board.is_valid_move(2, 3))
        self.assertFalse(board.place_move(2, 3, PLAYER_AI))
        self.assertFalse(board.place_move(-1, 0, PLAYER_AI))
        self.assertFalse(board.place_move(5, 0, PLAYER_AI))

    def test_undo_and_reset(self):
        board = Board(size=5)
        board.place_move(0, 0, PLAYER_HUMAN)
        board.place_move(1, 1, PLAYER_AI)

        self.assertEqual(board.undo_move(), (1, 1, PLAYER_AI))
        self.assertEqual(board.grid[1][1], EMPTY)
        self.assertEqual(board.get_last_move(), (0, 0, PLAYER_HUMAN))

        board.reset()
        self.assertEqual(board.grid[0][0], EMPTY)
        self.assertIsNone(board.get_last_move())
        self.assertIsNone(board.undo_move())

    def test_is_full(self):
        board = Board(size=2)
        board.place_move(0, 0, PLAYER_HUMAN)
        board.place_move(0, 1, PLAYER_AI)
        board.place_move(1, 0, PLAYER_HUMAN)
        self.assertFalse(board.is_full())
        board.place_move(1, 1, PLAYER_AI)
        self.assertTrue(board.is_full())


class TestRules(unittest.TestCase):
    def test_horizontal_win(self):
        board = Board(size=10)
        for col in range(1, 6):
            board.place_move(4, col, PLAYER_HUMAN)
        self.assertTrue(check_win(board.grid, 4, 3, PLAYER_HUMAN))
        self.assertEqual(
            get_winning_cells(board.grid, 4, 3, PLAYER_HUMAN),
            [(4, 1), (4, 2), (4, 3), (4, 4), (4, 5)],
        )

    def test_vertical_win(self):
        board = Board(size=10)
        for row in range(2, 7):
            board.place_move(row, 5, PLAYER_AI)
        self.assertTrue(check_win(board.grid, 6, 5, PLAYER_AI))

    def test_main_diagonal_win(self):
        board = Board(size=10)
        for i in range(5):
            board.place_move(i, i, PLAYER_HUMAN)
        self.assertTrue(check_win(board.grid, 2, 2, PLAYER_HUMAN))

    def test_anti_diagonal_win_more_than_five(self):
        board = Board(size=10)
        for i in range(6):
            board.place_move(i, 6 - i, PLAYER_AI)
        self.assertTrue(check_win(board.grid, 3, 3, PLAYER_AI))

    def test_no_win_with_four(self):
        board = Board(size=10)
        for col in range(4):
            board.place_move(0, col, PLAYER_HUMAN)
        self.assertFalse(check_win(board.grid, 0, 2, PLAYER_HUMAN))
        self.assertEqual(get_winning_cells(board.grid, 0, 2, PLAYER_HUMAN), [])

    def test_is_full_grid(self):
        board = Board(size=2)
        self.assertFalse(is_full(board.grid))
        board.place_move(0, 0, PLAYER_HUMAN)
        board.place_move(0, 1, PLAYER_AI)
        board.place_move(1, 0, PLAYER_AI)
        board.place_move(1, 1, PLAYER_HUMAN)
        self.assertTrue(is_full(board.grid))


if __name__ == "__main__":
    unittest.main()
