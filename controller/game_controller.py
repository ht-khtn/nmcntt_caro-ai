from game import (
    EMPTY,
    PLAYER_AI,
    PLAYER_HUMAN,
    Board,
    check_draw,
    check_win,
)


class GameController:

    HUMAN_PLAYER = PLAYER_HUMAN
    COMPUTER_PLAYER = PLAYER_AI
    EMPTY_CELL = EMPTY

    def __init__(self, board_size, ai_player, win_length=5, mode="pvc"):
        if board_size <= 0:
            raise ValueError("board_size must be greater than zero")
        self._validate_win_length(board_size, win_length)

        self.board_size = board_size
        self.ai_player = ai_player
        self.win_length = win_length
        self.mode = self._validate_mode(mode)
        self.board_model = Board(board_size)
        self.current_player = self.HUMAN_PLAYER

        self.winner = None
        self.game_over = False
        self.is_draw = False
        self.restart_game()

    @property
    def board(self):
        return self.board_model.grid

    @staticmethod
    def _validate_mode(mode):
        if mode not in ("pvp", "pvc"):
            raise ValueError("mode must be 'pvp' or 'pvc'")
        return mode

    @staticmethod
    def _validate_win_length(board_size, win_length):
        if win_length <= 0 or win_length > board_size:
            raise ValueError("win_length must be between 1 and board_size")

    def configure_game(self, board_size, mode):
        if board_size <= 0:
            raise ValueError("board_size must be greater than zero")
        mode = self._validate_mode(mode)
        self._validate_win_length(board_size, self.win_length)
        self.board_size = board_size
        self.mode = mode
        self.board_model = Board(board_size)
        self.restart_game()

    def handle_move(self, row, col):
        if self.mode == "pvp":
            if self.game_over:
                return False
            if not self.board_model.place_move(row, col, self.current_player):
                return False

            player = self.current_player
            self._update_game_state(row, col, player)
            if not self.game_over:
                self.current_player = (
                    self.COMPUTER_PLAYER
                    if player == self.HUMAN_PLAYER
                    else self.HUMAN_PLAYER
                )
            return True

        return self.handle_human_move(row, col)

    def handle_human_move(self, row, col):
        if (
            self.mode != "pvc"
            or self.game_over
            or self.current_player != self.HUMAN_PLAYER
        ):
            return False
        if not self.board_model.place_move(row, col, self.HUMAN_PLAYER):
            return False

        self._update_game_state(row, col, self.HUMAN_PLAYER)
        if not self.game_over:
            self.current_player = self.COMPUTER_PLAYER
            self._handle_ai_move()
        return True

    def _handle_ai_move(self):
        move = self.ai_player.AI_choosen_minimax(self.board)
        if move is None:
            if check_draw(self.board):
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

        if not self.board_model.place_move(row, col, self.COMPUTER_PLAYER):
            raise RuntimeError(f"AI returned an illegal move: {move!r}")

        self._update_game_state(row, col, self.COMPUTER_PLAYER)
        if not self.game_over:
            self.current_player = self.HUMAN_PLAYER

    def restart_game(self):
        self.board_model.reset()
        self.current_player = self.HUMAN_PLAYER
        self.winner = None
        self.game_over = False
        self.is_draw = False

    def _update_game_state(self, row, col, player):
        if check_win(self.board, row, col, player, self.win_length):
            self.winner = player
            self.game_over = True
        elif check_draw(self.board):
            self.game_over = True
            self.is_draw = True
