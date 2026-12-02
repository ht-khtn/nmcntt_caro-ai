from collections.abc import Sequence

EMPTY = "-"
PLAYER_HUMAN = 1
PLAYER_AI = 2
DEFAULT_BOARD_SIZE = 15


def is_full(
    grid: Sequence[Sequence[str | int]], empty_symbol: str = EMPTY
) -> bool:
    """Trả về ``True`` nếu mọi hàng đều không còn ô mang ký hiệu ô trống."""
    return all(empty_symbol not in row for row in grid)


class Board:
    """Quản lý ma trận bàn cờ Caro cùng lịch sử các nước đã đánh."""

    def __init__(self, size: int = DEFAULT_BOARD_SIZE) -> None:
        if size <= 0:
            raise ValueError("Board size must be a positive integer.")
        self.size = size
        self.grid: list[list[str | int]] = [[EMPTY] * size for _ in range(size)]
        self.move_history: list[tuple[int, int, int]] = []

    def is_within_bounds(self, row: int, col: int) -> bool:
        """Kiểm tra tọa độ hàng và cột có nằm trong phạm vi bàn cờ hay không."""
        return 0 <= row < self.size and 0 <= col < self.size

    def is_valid_move(self, row: int, col: int) -> bool:
        """Kiểm tra tọa độ hợp lệ và ô tương ứng hiện vẫn đang trống."""
        return self.is_within_bounds(row, col) and self.grid[row][col] == EMPTY

    def place_move(self, row: int, col: int, player: int) -> bool:
        """Đặt quân của người chơi vào ô trống; trả về ``False`` nếu không hợp lệ."""
        if not self.is_valid_move(row, col):
            return False
        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        return True

    def undo_move(self) -> tuple[int, int, int] | None:
        """Gỡ nước đi cuối cùng và trả về ``(hàng, cột, người chơi)``; trả về ``None`` nếu chưa có nước đi."""
        if not self.move_history:
            return None
        row, col, player = self.move_history.pop()
        self.grid[row][col] = EMPTY
        return (row, col, player)

    def get_last_move(self) -> tuple[int, int, int] | None:
        """Trả về ``(hàng, cột, người chơi)`` của nước gần nhất, hoặc ``None`` nếu lịch sử trống."""
        return self.move_history[-1] if self.move_history else None

    def is_full(self) -> bool:
        """Kiểm tra bàn cờ đã kín và không còn ô trống để đánh hay chưa."""
        return is_full(self.grid)

    def get_board(self) -> list[list[str | int]]:
        """Trả về bản sao từng hàng để bên gọi không sửa trực tiếp bàn cờ gốc."""
        return [row[:] for row in self.grid]

    def reset(self) -> None:
        """Xóa toàn bộ quân cờ và lịch sử nước đi để bắt đầu ván mới."""
        self.grid = [[EMPTY] * self.size for _ in range(self.size)]
        self.move_history.clear()
