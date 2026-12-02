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
    """Thu thập các ô liên tiếp cùng quân với người chơi theo hướng đã cho."""
    cells: list[tuple[int, int]] = []
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    r, c = row + dr, col + dc

    while 0 <= r < rows and 0 <= c < cols and board[r][c] == player:
        cells.append((r, c))
        r += dr
        c += dc

    return cells


def get_consecutive_cells(
    board: list[list],
    row: int,
    col: int,
    player: int,
    dr: int,
    dc: int,
) -> list[tuple[int, int]]:
    """Trả về chuỗi quân liên tiếp để luật chơi và AI cùng sử dụng khi kiểm tra."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    if not (0 <= row < rows and 0 <= col < cols) or board[row][col] != player:
        return []

    return [(row, col)] + _collect_direction(board, row, col, player, dr, dc)


def get_winning_cells(
    board: list[list],
    row: int,
    col: int,
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
) -> list[tuple[int, int]]:
    """Trả về tọa độ chuỗi thắng nếu nước đi hợp lệ tạo đủ quân liên tiếp; nếu không, trả về danh sách rỗng."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    if not (0 <= row < rows and 0 <= col < cols) or board[row][col] != player:
        return []

    for dr, dc in DIRECTIONS:
        backward = get_consecutive_cells(board, row, col, player, -dr, -dc)
        forward = get_consecutive_cells(board, row, col, player, dr, dc)
        line = list(reversed(backward[1:])) + forward
        if len(line) >= win_length:
            return line

    return []


def has_won(
    board: list[list],
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
) -> bool:
    """Kiểm tra người chơi có chuỗi quân chiến thắng ở bất kỳ vị trí nào hay không."""
    for row in range(len(board)):
        for col in range(len(board[row])):
            if board[row][col] != player:
                continue
            if any(
                len(get_consecutive_cells(board, row, col, player, dr, dc))
                >= win_length
                for dr, dc in DIRECTIONS
            ):
                return True
    return False


def check_win(
    board: list[list],
    row: int,
    col: int,
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
) -> bool:
    """Kiểm tra nước đi có tạo thành ít nhất ``win_length`` quân liên tiếp hay không."""
    return bool(get_winning_cells(board, row, col, player, win_length))
