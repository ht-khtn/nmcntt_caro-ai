import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.Public import Minimax
from controller.game_controller import GameController


class FixedAI:
    def __init__(self, move):
        self.move = move
        self.calls = 0
        self.received_board = []

    def choose_move(self, board):
        self.calls += 1
        self.received_board = [row[:] for row in board]
        return self.move


class GameControllerTests(unittest.TestCase):
    def test_human_move_is_followed_by_ai_move(self):
        ai = FixedAI((1, 1))
        controller = GameController(3, ai, win_length=3)

        accepted = controller.handle_human_move(0, 0)

        self.assertTrue(accepted)
        self.assertEqual(controller.board[0][0], GameController.HUMAN_PLAYER)
        self.assertEqual(controller.board[1][1], GameController.COMPUTER_PLAYER)
        self.assertEqual(controller.current_player, GameController.HUMAN_PLAYER)
        self.assertEqual(ai.calls, 1)
        self.assertEqual(ai.received_board[0][0], GameController.HUMAN_PLAYER)
        self.assertFalse(controller.game_over)

    def test_invalid_or_occupied_human_move_is_rejected(self):
        ai = FixedAI((1, 1))
        controller = GameController(3, ai, win_length=3)

        self.assertFalse(controller.handle_human_move(-1, 0))
        self.assertFalse(controller.handle_human_move(3, 0))
        self.assertTrue(controller.handle_human_move(0, 0))
        self.assertFalse(controller.handle_human_move(0, 0))

        self.assertEqual(ai.calls, 1)

    def test_human_win_ends_game_without_calling_ai(self):
        ai = FixedAI((2, 2))
        controller = GameController(3, ai, win_length=3)
        controller.board[0][0] = GameController.HUMAN_PLAYER
        controller.board[0][1] = GameController.HUMAN_PLAYER

        accepted = controller.handle_human_move(0, 2)

        self.assertTrue(accepted)
        self.assertTrue(controller.game_over)
        self.assertFalse(controller.is_draw)
        self.assertEqual(controller.winner, GameController.HUMAN_PLAYER)
        self.assertEqual(ai.calls, 0)

    def test_restart_clears_board_and_result(self):
        controller = GameController(3, FixedAI((1, 1)), win_length=3)
        controller.handle_human_move(0, 0)

        controller.restart_game()

        self.assertEqual(controller.board, [["-"] * 3 for _ in range(3)])
        self.assertEqual(controller.board_model.move_history, [])
        self.assertEqual(controller.current_player, GameController.HUMAN_PLAYER)
        self.assertIsNone(controller.winner)
        self.assertFalse(controller.game_over)
        self.assertFalse(controller.is_draw)

    def test_resume_game_only_restores_an_active_game_and_is_repeatable(self):
        source = GameController(3, win_length=3, mode="pvp")
        source.handle_move(0, 0)
        source.handle_move(1, 1)

        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "game.json"
            source.save_game(save_file)
            restored = GameController(3, win_length=3, mode="pvp")

            self.assertTrue(restored.resume_game(save_file))
            saved_board = [row[:] for row in restored.board]
            saved_history = restored.board_model.move_history[:]
            self.assertTrue(restored.resume_game(save_file))

        self.assertEqual(restored.board, saved_board)
        self.assertEqual(restored.board_model.move_history, saved_history)
        self.assertFalse(restored.game_over)

    def test_resume_game_skips_a_saved_winner_without_mutating_current_game(self):
        source = GameController(3, win_length=3, mode="pvp")
        for move in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2)):
            source.handle_move(*move)

        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "game.json"
            source.save_game(save_file)
            target = GameController(3, win_length=3, mode="pvp")
            board_before = [row[:] for row in target.board]

            self.assertFalse(target.resume_game(save_file))

        self.assertEqual(target.board, board_before)
        self.assertEqual(target.board_model.move_history, [])
        self.assertFalse(target.game_over)

    def test_resume_game_skips_a_saved_draw(self):
        source = GameController(3, win_length=3, mode="pvp")
        draw_moves = (
            (0, 0), (0, 1), (0, 2),
            (1, 1), (1, 0), (1, 2),
            (2, 1), (2, 0), (2, 2),
        )
        for move in draw_moves:
            self.assertTrue(source.handle_move(*move))
        self.assertTrue(source.is_draw)

        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "game.json"
            source.save_game(save_file)
            target = GameController(3, win_length=3, mode="pvp")

            self.assertFalse(target.resume_game(save_file))

        self.assertEqual(target.board_model.move_history, [])
        self.assertFalse(target.game_over)

    def test_resume_game_rejects_malformed_save_without_mutating_state(self):
        controller = GameController(3, win_length=3, mode="pvp")
        controller.handle_move(0, 0)
        board_before = [row[:] for row in controller.board]

        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "game.json"
            save_file.write_text("{", encoding="utf-8")

            with self.assertRaises(json.JSONDecodeError):
                controller.resume_game(save_file)

        self.assertEqual(controller.board, board_before)
        self.assertEqual(len(controller.board_model.move_history), 1)

    def test_resume_game_returns_false_when_save_file_is_missing(self):
        controller = GameController(3, win_length=3, mode="pvp")

        with tempfile.TemporaryDirectory() as directory:
            missing_file = Path(directory) / "missing.json"
            self.assertFalse(controller.resume_game(missing_file))

        self.assertEqual(controller.board_model.move_history, [])
        self.assertFalse(controller.game_over)

    def test_clear_saved_game_removes_existing_file_and_is_repeatable(self):
        controller = GameController(3, win_length=3, mode="pvp")

        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "game.json"
            save_file.write_text("saved", encoding="utf-8")
            controller.SAVE_FILE = save_file

            controller.clear_saved_game()
            controller.clear_saved_game()

            self.assertFalse(save_file.exists())

    @patch("controller.game_controller.ctypes.WinDLL", create=True)
    def test_confirm_exit_from_menu_clears_save_instead_of_saving(self, load_dll):
        load_dll.return_value.MessageBoxW.return_value = 6
        controller = GameController(3, win_length=3, mode="pvp")

        with (
            patch.object(controller, "clear_saved_game") as clear_saved_game,
            patch.object(controller, "save_game") as save_game,
        ):
            self.assertTrue(controller.confirm_exit(save_current_game=False))

        clear_saved_game.assert_called_once_with()
        save_game.assert_not_called()

    @patch("controller.game_controller.ctypes.WinDLL", create=True)
    def test_confirm_exit_returns_true_when_windows_dialog_is_accepted(self, load_dll):
        load_dll.return_value.MessageBoxW.return_value = 6
        controller = GameController(3, win_length=3, mode="pvp")

        with patch.object(controller, "save_game") as save_game:
            self.assertTrue(controller.confirm_exit())

        save_game.assert_called_once_with(GameController.SAVE_FILE)

    @patch("controller.game_controller.ctypes.WinDLL", create=True)
    def test_confirm_exit_returns_false_when_windows_dialog_is_cancelled(self, load_dll):
        load_dll.return_value.MessageBoxW.return_value = 7
        controller = GameController(3, win_length=3, mode="pvp")

        with patch.object(controller, "save_game") as save_game:
            self.assertFalse(controller.confirm_exit())

        save_game.assert_not_called()

    def test_pvp_moves_alternate_without_calling_ai(self):
        controller = GameController(3, win_length=3, mode="pvp")

        self.assertTrue(controller.handle_move(0, 0))
        self.assertEqual(controller.current_player, GameController.COMPUTER_PLAYER)
        self.assertTrue(controller.handle_move(1, 1))
        self.assertEqual(controller.current_player, GameController.HUMAN_PLAYER)
        self.assertEqual(controller.board[0][0], GameController.HUMAN_PLAYER)
        self.assertEqual(controller.board[1][1], GameController.COMPUTER_PLAYER)
        self.assertEqual(
            controller.board_model.move_history,
            [(0, 0, GameController.HUMAN_PLAYER),
             (1, 1, GameController.COMPUTER_PLAYER)],
        )

    def test_configure_game_resets_board_and_applies_settings(self):
        controller = GameController(3, FixedAI((1, 1)), win_length=3)
        controller.handle_human_move(0, 0)

        controller.configure_game(5, "pvp")

        self.assertEqual(controller.board_size, 5)
        self.assertEqual(controller.mode, "pvp")
        self.assertEqual(controller.board, [["-"] * 5 for _ in range(5)])
        self.assertEqual(controller.current_player, GameController.HUMAN_PLAYER)

    def test_configure_game_can_update_win_length_for_selected_board(self):
        controller = GameController(5, FixedAI((1, 1)), win_length=5)

        controller.configure_game(3, "pvc", win_length=3)

        self.assertEqual(controller.board_size, 3)
        self.assertEqual(controller.win_length, 3)
        self.assertEqual(controller.board, [["-"] * 3 for _ in range(3)])

    def test_configure_game_updates_minimax_win_length(self):
        ai = Minimax(
            GameController.COMPUTER_PLAYER,
            GameController.HUMAN_PLAYER,
            win_length=5,
        )
        controller = GameController(5, ai, win_length=5)

        controller.configure_game(3, "pvc", win_length=3)

        self.assertEqual(ai.win_length, 3)
        self.assertEqual(ai.evaluator.win_length, 3)

    def test_win_length_must_fit_board_size(self):
        with self.assertRaises(ValueError):
            GameController(3, FixedAI((1, 1)))

        controller = GameController(5, FixedAI((1, 1)))
        with self.assertRaises(ValueError):
            controller.configure_game(3, "pvp")

        self.assertEqual(controller.board_size, 5)


if __name__ == "__main__":
    unittest.main()
