from collections.abc import Sequence

EMPTY = "-"
PLAYER_HUMAN = 1
PLAYER_AI = 2
DEFAULT_BOARD_SIZE = 15


def is_full(
    grid: Sequence[Sequence[str | int]], empty_symbol: str = EMPTY
) -> bool:
    """Return True if full; extracted from the former rules.check_draw helper."""
    return all(empty_symbol not in row for row in grid)


class Board:
    """Manages the 2D Caro board state and move history."""

    def __init__(self, size: int = DEFAULT_BOARD_SIZE) -> None:
        if size <= 0:
            raise ValueError("Board size must be a positive integer.")
        self.size = size
        self.grid: list[list[str | int]] = [[EMPTY] * size for _ in range(size)]
        self.move_history: list[tuple[int, int, int]] = []

    def is_within_bounds(self, row: int, col: int) -> bool:
        """Return True if (row, col) is inside the board."""
        return 0 <= row < self.size and 0 <= col < self.size

    def is_valid_move(self, row: int, col: int) -> bool:
        """Return True if (row, col) is in bounds and currently empty."""
        return self.is_within_bounds(row, col) and self.grid[row][col] == EMPTY

    def place_move(self, row: int, col: int, player: int) -> bool:
        """Place a piece for `player` at (row, col). Return False if invalid."""
        if not self.is_valid_move(row, col):
            return False
        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        return True

    def undo_move(self) -> tuple[int, int, int] | None:
        """Revert and return the last move (row, col, player), or None if empty."""
        if not self.move_history:
            return None
        row, col, player = self.move_history.pop()
        self.grid[row][col] = EMPTY
        return (row, col, player)

    def get_last_move(self) -> tuple[int, int, int] | None:
        """Return the most recent move (row, col, player), or None if no moves."""
        return self.move_history[-1] if self.move_history else None

    def is_full(self) -> bool:
        """Return True if there are no empty cells left on the board."""
        return is_full(self.grid)

    def get_board(self) -> list[list[str | int]]:
        """Return a shallow-copied 2D list of the current board state."""
        return [row[:] for row in self.grid]

    def reset(self) -> None:
        """Clear the board and move history for a new game."""
        self.grid = [[EMPTY] * self.size for _ in range(self.size)]
        self.move_history.clear()
