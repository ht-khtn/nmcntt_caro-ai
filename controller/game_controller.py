import ctypes
from ctypes import wintypes
from pathlib import Path
from typing import Protocol, runtime_checkable

from controller.game_storage import load_saved_game, save_game_state
from game import (
    EMPTY,
    PLAYER_AI,
    PLAYER_HUMAN,
    Board,
    check_win,
)


class MoveChooser(Protocol):
    """Mô tả phương thức tối thiểu mà bộ chọn nước đi của AI phải cung cấp."""

    def choose_move(
        self, board: list[list[str | int]]
    ) -> tuple[int, int] | None: ...

    def record_game_state(self, board: list[list[str | int]], symbol: int) -> None: ...

    def learn_from_game(self, winner: int | None, is_draw: bool) -> None: ...


@runtime_checkable #có thể kiểm tra lúc chương tình đang chạy -> optional
class WinLengthConfigurable(Protocol):
    def configure_win_length(self, win_length: int) -> None: ...


class GameController:

    """Điều phối lượt chơi, bàn cờ, luật thắng và lời gọi tới AI."""

    HUMAN_PLAYER = PLAYER_HUMAN
    COMPUTER_PLAYER = PLAYER_AI
    EMPTY_CELL = EMPTY
    SAVE_FILE = Path(__file__).resolve().parent.parent / "saved_game.json"

    def __init__(
        self,
        board_size: int,
        ai_player: MoveChooser | None = None,
        win_length: int = 5,
        mode: str = "pvc",
    ):
        if board_size <= 0:
            raise ValueError("board_size must be greater than zero")
        self._validate_win_length(board_size, win_length)

        mode = self._validate_mode(mode)
        self._validate_move_chooser(mode, ai_player)
        self.board_size = board_size
        self.ai_player = ai_player
        self.win_length = win_length
        self.mode = mode
        self.board_model = Board(board_size)
        self.current_player = self.HUMAN_PLAYER

        self.winner = None
        self.game_over = False
        self.is_draw = False
        self._result_notified = False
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

    @staticmethod
    def _validate_move_chooser(mode, ai_player):
        if mode == "pvc" and ai_player is None:
            raise ValueError("ai_player is required in 'pvc' mode")

    def configure_game(self, board_size, mode, win_length=None):
        if board_size <= 0:
            raise ValueError("board_size must be greater than zero")
        mode = self._validate_mode(mode)
        self._validate_move_chooser(mode, self.ai_player)
        if win_length is None:
            win_length = self.win_length
        self._validate_win_length(board_size, win_length)
        if isinstance(self.ai_player, WinLengthConfigurable):
            self.ai_player.configure_win_length(win_length)
        self.board_size = board_size
        self.mode = mode
        self.win_length = win_length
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

        self._record_ai_game_state(self.HUMAN_PLAYER)
        self._update_game_state(row, col, self.HUMAN_PLAYER)
        if not self.game_over:
            self.current_player = self.COMPUTER_PLAYER
            self._handle_ai_move()
        return True

    def _handle_ai_move(self):
        if self.ai_player is None:
            raise RuntimeError("AI player is required in 'pvc' mode")
        move = self.ai_player.choose_move(self.board)
        if move is None:
            if self.board_model.is_full():
                self.winner = None
                self.game_over = True
                self.is_draw = True
                self._notify_ai_game_end()
                return
            raise RuntimeError("AI returned no move while empty cells remain")

        if (
            not isinstance(move, (tuple, list))
            or len(move) != 2
            or not all(isinstance(value, int) for value in move)
        ):
            raise RuntimeError(f"AI returned an invalid move: {move!r}")

        row, col = move
        if not self.board_model.place_move(row, col, self.COMPUTER_PLAYER):
            raise RuntimeError(f"AI returned an illegal move: {move!r}")

        self._record_ai_game_state(self.COMPUTER_PLAYER)
        self._update_game_state(row, col, self.COMPUTER_PLAYER)
        if not self.game_over:
            self.current_player = self.HUMAN_PLAYER

    def _record_ai_game_state(self, symbol):
        if self.mode != "pvc" or self.ai_player is None:
            return
        record_game_state = getattr(self.ai_player, "record_game_state", None)
        if callable(record_game_state):
            record_game_state(self.board, symbol)

    def _notify_ai_game_end(self):
        if (
            self.mode != "pvc"
            or self.ai_player is None
            or not self.game_over
            or self._result_notified
        ):
            return

        learn_from_game = getattr(self.ai_player, "learn_from_game", None)
        if callable(learn_from_game):
            self._result_notified = True
            learn_from_game(self.winner, self.is_draw)

    def save_game(self, file_path):
        """Lưu cấu hình, bàn cờ và trạng thái ván hiện tại."""
        save_game_state(self, file_path)

    def clear_saved_game(self):
        """Xóa bản lưu hiện tại nếu tồn tại."""
        self.SAVE_FILE.unlink(missing_ok=True)

    def load_game(self, file_path):
        """Khôi phục ván từ tệp sau khi xác thực toàn bộ dữ liệu."""
        restored = load_saved_game(self, file_path)
        self._result_notified = False
        return restored

    def resume_game(self, file_path):
        """Tiếp tục ván nếu dữ liệu lưu hợp lệ và ván chưa kết thúc."""
        try:
            restored = load_saved_game(self, file_path, active_only=True)
            if restored:
                self._result_notified = False
            return restored
        except FileNotFoundError:
            return False

    def restart_game(self):
        self.board_model.reset()
        self.current_player = self.HUMAN_PLAYER
        self.winner = None
        self.game_over = False
        self.is_draw = False
        self._result_notified = False

    # Đoạn code xử lý confirm trước khi thoát
    def confirm_exit(self, save_current_game=True):
        message_box = ctypes.WinDLL("user32", use_last_error=True).MessageBoxW
        message_box.argtypes = (
            wintypes.HWND,
            wintypes.LPCWSTR,
            wintypes.LPCWSTR,
            wintypes.UINT,
        )
        message_box.restype = ctypes.c_int
        result = message_box(
            None,
            "Bạn có chắc muốn thoát trò chơi không?",
            "Xác nhận thoát",
            0x00000004 | 0x00000020 | 0x00000100,
        )
        # auto-save khi thoát
        if result != 6:
            return False
        if save_current_game:
            self.save_game(self.SAVE_FILE)
        else:
            self.clear_saved_game()
        return True
    #

    def _update_game_state(self, row, col, player):
        if check_win(self.board, row, col, player, self.win_length):
            self.winner = player
            self.game_over = True
        elif self.board_model.is_full():
            self.game_over = True
            self.is_draw = True
        if self.game_over:
            self._notify_ai_game_end()
