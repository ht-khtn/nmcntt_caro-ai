import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import main
from ui.app import CaroApp, PlayScreen


class MainTests(unittest.TestCase):
    def run_main_with_save_file(self, save_exists, resumed_game=False):
        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "saved_game.json"
            if save_exists:
                save_file.touch()

            controller = Mock()
            controller.SAVE_FILE = save_file
            controller.resume_game.return_value = resumed_game
            app = Mock()

            with (
                patch.object(main, "Minimax"),
                patch.object(main, "GameController", return_value=controller),
                patch.object(main, "CaroApp", return_value=app),
            ):
                main.main()

            return controller, app

    def test_active_save_is_resumed_and_opens_game_screen(self):
        controller, app = self.run_main_with_save_file(
            save_exists=True,
            resumed_game=True,
        )

        controller.resume_game.assert_called_once_with(controller.SAVE_FILE)
        app.go.assert_called_once_with("play")
        app.run.assert_called_once_with()

    def test_finished_save_does_not_open_game_screen(self):
        controller, app = self.run_main_with_save_file(
            save_exists=True,
            resumed_game=False,
        )

        controller.resume_game.assert_called_once_with(controller.SAVE_FILE)
        app.go.assert_not_called()
        app.run.assert_called_once_with()

    def test_missing_save_starts_on_intro_screen(self):
        controller, app = self.run_main_with_save_file(save_exists=False)

        controller.resume_game.assert_called_once_with(controller.SAVE_FILE)
        app.go.assert_not_called()
        app.run.assert_called_once_with()

    def test_leaving_play_screen_clears_saved_game(self):
        app = object.__new__(CaroApp)
        app.controller = Mock()
        app.screen = object.__new__(PlayScreen)
        app.screens = {"intro": lambda _: "intro"}

        app.go("intro")

        app.controller.clear_saved_game.assert_called_once_with()
        self.assertEqual(app.screen, "intro")


if __name__ == "__main__":
    unittest.main()
