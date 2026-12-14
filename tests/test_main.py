import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import main


class MainTests(unittest.TestCase):
    def run_main_with_save_file(self, save_exists):
        with tempfile.TemporaryDirectory() as directory:
            save_file = Path(directory) / "saved_game.json"
            if save_exists:
                save_file.touch()

            controller = Mock()
            controller.SAVE_FILE = save_file
            app = Mock()

            with (
                patch.object(main, "Minimax"),
                patch.object(main, "GameController", return_value=controller),
                patch.object(main, "CaroApp", return_value=app),
            ):
                main.main()

            return controller, app

    def test_existing_save_is_loaded_and_opens_game_screen(self):
        controller, app = self.run_main_with_save_file(save_exists=True)

        controller.load_game.assert_called_once_with(controller.SAVE_FILE)
        app.go.assert_called_once_with("play")
        app.run.assert_called_once_with()

    def test_missing_save_starts_on_intro_screen(self):
        controller, app = self.run_main_with_save_file(save_exists=False)

        controller.load_game.assert_not_called()
        app.go.assert_not_called()
        app.run.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
