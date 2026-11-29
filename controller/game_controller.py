from typing import Union

from ai.Algorithm import Check


class GameController:

    HUMAN_PLAYER = 1
    COMPUTER_PLAYER = 2
    EMPTY_CELL = "-"

    def __init__(self, board_size, ai_player, win_length=5):
        if board_size <= 0:
            raise ValueError("board_size must be greater than zero")

        self.board_size = board_size
        self.ai_player = ai_player
        self.win_length = win_length
        self.checker = Check(
            self.COMPUTER_PLAYER,
            self.HUMAN_PLAYER,
            self.win_length,
        )

        self.board: list[list[Union[int, str]]] = []
        self.current_player = self.HUMAN_PLAYER

        self.winner = None
        self.game_over = False
        self.is_draw = False
        self.restart_game()

    def handle_human_move(self, row, col):
        if self.game_over or self.current_player != self.HUMAN_PLAYER:
            return False
        if not (0 <= row < self.board_size and 0 <= col < self.board_size):
            return False
        if self.board[row][col] != self.EMPTY_CELL:
            return False

        self.board[row][col] = self.HUMAN_PLAYER
        self._update_game_state(self.HUMAN_PLAYER)
        if not self.game_over:
            self.current_player = self.COMPUTER_PLAYER
            self._handle_ai_move()
        return True

    def _handle_ai_move(self):
        move = self.ai_player.AI_choosen_minimax(self.board)
        if move is None:
            if self.checker.check_full(self.board):
                self.game_over = True
                self.is_draw = True
                return
            raise RuntimeError("AI returned no move while empty cells remain")

        if (
            not isinstance(move, (tuple, list))
            or len(move) != 2
            or not all(isinstance(value, int) for value in move)
        ):
            raise RuntimeError(f"AI returned an invalid move: {move!r}")

        row, col = move
        if (
            not (0 <= row < self.board_size and 0 <= col < self.board_size)
            or self.board[row][col] != self.EMPTY_CELL
        ):
            raise RuntimeError(f"AI returned an illegal move: {move!r}")

        self.board[row][col] = self.COMPUTER_PLAYER
        self._update_game_state(self.COMPUTER_PLAYER)
        if not self.game_over:
            self.current_player = self.HUMAN_PLAYER

    def restart_game(self):
        self.board = [
            [self.EMPTY_CELL for _ in range(self.board_size)]
            for _ in range(self.board_size)
        ]
        self.current_player = self.HUMAN_PLAYER
        self.winner = None
        self.game_over = False
        self.is_draw = False

    def _update_game_state(self, player):
        if self.checker.check_win(self.board, player):
            self.winner = player
            self.game_over = True
        elif self.checker.check_full(self.board):
            self.game_over = True
            self.is_draw = True
