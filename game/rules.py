from game.board import EMPTY

DEFAULT_WIN_LENGTH = 5
BLOCKED_RULE_BOARD_SIZE = 15
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def _uses_blocked_both_ends(
    board: list[list],
    block_both_ends: bool | None = None,
) -> bool:
    """Áp dụng luật chặn 2 đầu mặc định cho bàn cờ 15x15."""
    if block_both_ends is not None:
        return block_both_ends
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    return rows == BLOCKED_RULE_BOARD_SIZE and cols == BLOCKED_RULE_BOARD_SIZE


def _is_blocked_cell(
    board: list[list],
    row: int,
    col: int,
    player: int,
    rows: int,
    cols: int,
) -> bool:
    """Trả về True nếu ô nằm ngoài biên bàn cờ (bức tường) hoặc chứa quân đối thủ."""
    if not (0 <= row < rows and 0 <= col < cols):
        return True
    cell = board[row][col]
    return cell != EMPTY and cell != player


def _is_blocked_both_ends(
    board: list[list],
    start_row: int,
    start_col: int,
    end_row: int,
    end_col: int,
    player: int,
    dr: int,
    dc: int,
) -> bool:
    """Kiểm tra cả hai đầu chuỗi có đều bị chặn (quân đối thủ hoặc biên bàn cờ) hay không."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0

    before_r, before_c = start_row - dr, start_col - dc
    while (
        0 <= before_r < rows
        and 0 <= before_c < cols
        and board[before_r][before_c] == player
    ):
        before_r -= dr
        before_c -= dc

    after_r, after_c = end_row + dr, end_col + dc
    while (
        0 <= after_r < rows
        and 0 <= after_c < cols
        and board[after_r][after_c] == player
    ):
        after_r += dr
        after_c += dc

    return _is_blocked_cell(board, before_r, before_c, player, rows, cols) and (
        _is_blocked_cell(board, after_r, after_c, player, rows, cols)
    )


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
    block_both_ends: bool | None = None,
) -> list[tuple[int, int]]:
    """Trả về tọa độ chuỗi thắng nếu nước đi hợp lệ tạo đủ quân liên tiếp; nếu không, trả về danh sách rỗng."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    if win_length <= 0 or not (0 <= row < rows and 0 <= col < cols):
        return []
    if board[row][col] != player:
        return []

    enforce_block = _uses_blocked_both_ends(board, block_both_ends)
    for dr, dc in DIRECTIONS:
        backward = get_consecutive_cells(board, row, col, player, -dr, -dc)
        forward = get_consecutive_cells(board, row, col, player, dr, dc)
        line = list(reversed(backward[1:])) + forward
        if len(line) >= win_length:
            if not enforce_block or not _is_blocked_both_ends(
                board,
                line[0][0],
                line[0][1],
                line[-1][0],
                line[-1][1],
                player,
                dr,
                dc,
            ):
                return line

    return []


def has_won(
    board: list[list],
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
    block_both_ends: bool | None = None,
) -> bool:
    """Kiểm tra người chơi có chuỗi quân chiến thắng ở bất kỳ vị trí nào hay không."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    if win_length <= 0 or rows == 0:
        return False

    enforce_block = _uses_blocked_both_ends(board, block_both_ends)
    for row in range(rows):
        for col in range(len(board[row])):
            if board[row][col] != player:
                continue
            for dr, dc in DIRECTIONS:
                prev_r, prev_c = row - dr, col - dc
                if (
                    0 <= prev_r < rows
                    and 0 <= prev_c < cols
                    and board[prev_r][prev_c] == player
                ):
                    continue
                line = get_consecutive_cells(board, row, col, player, dr, dc)
                if len(line) >= win_length:
                    if not enforce_block or not _is_blocked_both_ends(
                        board,
                        line[0][0],
                        line[0][1],
                        line[-1][0],
                        line[-1][1],
                        player,
                        dr,
                        dc,
                    ):
                        return True
    return False


def check_win(
    board: list[list],
    row: int,
    col: int,
    player: int,
    win_length: int = DEFAULT_WIN_LENGTH,
    block_both_ends: bool | None = None,
) -> bool:
    """Kiểm tra nước đi có tạo chuỗi thắng bằng cửa sổ trượt quanh điểm đặt."""
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    if win_length <= 0 or not (0 <= row < rows and 0 <= col < cols):
        return False
    if board[row][col] != player:
        return False

    enforce_block = _uses_blocked_both_ends(board, block_both_ends)
    span = win_length - 1
    for dr, dc in DIRECTIONS:
        streak = 0
        start_r = start_c = 0
        for step in range(-span, span + 1):
            r = row + step * dr
            c = col + step * dc
            if 0 <= r < rows and 0 <= c < cols and board[r][c] == player:
                if streak == 0:
                    start_r, start_c = r, c
                streak += 1
                if streak >= win_length:
                    if not enforce_block or not _is_blocked_both_ends(
                        board, start_r, start_c, r, c, player, dr, dc
                    ):
                        return True
                    break
            else:
                streak = 0

    return False
