from game.board import EMPTY

DEFAULT_WIN_LENGTH = 5
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def _collect_direction(
    board: list[list],
    row: int,
    col: int,
    player: int,
    dr: int,
    dc: int,
) -> list[tuple[int, int]]:
    """Collect consecutive cells matching `player` starting adjacent to (row, col)."""
    cells: list[tuple[int, int]] = []
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    r, c = row + dr, col + dc

    while 0 <= r < rows and 0 <= c < cols and board[r][c] == player:
        cells.append((r, c))
        r += dr
        c += dc

    return cells


def get_winning_cells(
    board: list[list],
    row: int,
    col: int,
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
) -> list[tuple[int, int]]:
    """Return the winning line of coordinates if the move at (row, col) wins, else []."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    if not (0 <= row < rows and 0 <= col < cols) or board[row][col] != player:
        return []

    for dr, dc in DIRECTIONS:
        backward = _collect_direction(board, row, col, player, -dr, -dc)
        forward = _collect_direction(board, row, col, player, dr, dc)
        line = list(reversed(backward)) + [(row, col)] + forward
        if len(line) >= win_length:
            return line

    return []


def check_win(
    board: list[list],
    row: int,
    col: int,
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
) -> bool:
    """Return True if the move by `player` at (row, col) forms >= `win_length` in a row."""
    return bool(get_winning_cells(board, row, col, player, win_length))


def check_draw(board: list[list], empty_symbol: str = EMPTY) -> bool:
    """Return True if the board is completely filled."""
    return all(empty_symbol not in row for row in board)
