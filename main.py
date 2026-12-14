from ai.Public import Minimax
from controller.game_controller import GameController
from ui.app import CaroApp

BOARD_SIZE = 15
WIN_LENGTH = 5


def main():
    ai_player = Minimax(
        Computer=GameController.COMPUTER_PLAYER,
        Player=GameController.HUMAN_PLAYER,
        win_length=WIN_LENGTH,
    )
    controller = GameController(BOARD_SIZE, ai_player, win_length=WIN_LENGTH)
    has_saved_game = controller.SAVE_FILE.exists()
    if has_saved_game:
        controller.load_game(controller.SAVE_FILE)

    app = CaroApp(controller)
    if has_saved_game:
        app.go("play")
    app.run()


if __name__ == "__main__":
    main()
