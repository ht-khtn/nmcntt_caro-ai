import json
from pathlib import Path

from game import Board, check_win


def save_game_state(controller, file_path):
    """Lưu cấu hình, bàn cờ và trạng thái ván hiện tại vào tệp JSON."""
    state = {
        "version": 1,
        "board_size": controller.board_size,
        "mode": controller.mode,
        "win_length": controller.win_length,
        "board": controller.board,
        "move_history": controller.board_model.move_history,
        "current_player": controller.current_player,
        "winner": controller.winner,
        "game_over": controller.game_over,
        "is_draw": controller.is_draw,
    }
    Path(file_path).write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_saved_game(controller, file_path, *, active_only=False):
    """Khôi phục trạng thái ván từ tệp JSON đã được xác thực."""
    state = json.loads(Path(file_path).read_text(encoding="utf-8"))
    if (
        not isinstance(state, dict)
        or not isinstance(state.get("version"), int)
        or isinstance(state["version"], bool)
        or state["version"] != 1
    ):
        raise ValueError("Unsupported or invalid saved game")

    try:
        board_size = state["board_size"]
        mode = controller._validate_mode(state["mode"])
        win_length = state["win_length"]
        saved_board = state["board"]
        move_history = state["move_history"]
        current_player = state["current_player"]
        winner = state["winner"]
        game_over = state["game_over"]
        is_draw = state["is_draw"]
    except (KeyError, TypeError) as error:
        raise ValueError("Saved game is missing required data") from error

    if not isinstance(board_size, int) or isinstance(board_size, bool) or board_size <= 0:
        raise ValueError("Invalid board size in saved game")
    if not isinstance(win_length, int) or isinstance(win_length, bool):
        raise ValueError("Invalid win length in saved game")
    controller._validate_win_length(board_size, win_length)
    controller._validate_move_chooser(mode, controller.ai_player)
    if (
        not isinstance(saved_board, list)
        or len(saved_board) != board_size
        or any(not isinstance(row, list) or len(row) != board_size for row in saved_board)
        or any(
            cell != controller.EMPTY_CELL
            and (
                not isinstance(cell, int)
                or isinstance(cell, bool)
                or cell not in (controller.HUMAN_PLAYER, controller.COMPUTER_PLAYER)
            )
            for row in saved_board
            for cell in row
        )
    ):
        raise ValueError("Invalid board in saved game")
    if not isinstance(move_history, list):
        raise ValueError("Invalid move history in saved game")
    if (
        not isinstance(current_player, int)
        or isinstance(current_player, bool)
        or current_player not in (controller.HUMAN_PLAYER, controller.COMPUTER_PLAYER)
        or (
            winner is not None
            and (
                not isinstance(winner, int)
                or isinstance(winner, bool)
                or winner not in (controller.HUMAN_PLAYER, controller.COMPUTER_PLAYER)
            )
        )
        or not isinstance(game_over, bool)
        or not isinstance(is_draw, bool)
    ):
        raise ValueError("Invalid result state in saved game")

    restored_board = Board(board_size)
    expected_player = controller.HUMAN_PLAYER
    replay_winner = None
    replay_draw = False
    for move in move_history:
        if (
            not isinstance(move, list)
            or len(move) != 3
            or any(not isinstance(value, int) or isinstance(value, bool) for value in move)
        ):
            raise ValueError("Invalid move in saved game")
        row, col, player = move
        if player != expected_player or replay_winner is not None or replay_draw:
            raise ValueError("Inconsistent move order in saved game")
        if not restored_board.place_move(row, col, player):
            raise ValueError("Illegal move in saved game")
        if check_win(restored_board.grid, row, col, player, win_length):
            replay_winner = player
        elif restored_board.is_full():
            replay_draw = True
        expected_player = (
            controller.COMPUTER_PLAYER
            if player == controller.HUMAN_PLAYER
            else controller.HUMAN_PLAYER
        )

    if restored_board.grid != saved_board:
        raise ValueError("Board does not match move history in saved game")
    expected_game_over = replay_winner is not None or replay_draw
    expected_current_player = (
        restored_board.move_history[-1][2]
        if expected_game_over
        else expected_player
    )
    if (
        current_player != expected_current_player
        or winner != replay_winner
        or game_over is not expected_game_over
        or is_draw is not replay_draw
    ):
        raise ValueError("Inconsistent game state in saved game")

    if active_only and expected_game_over:
        return False

    configure_win_length = getattr(controller.ai_player, "configure_win_length", None)
    if callable(configure_win_length):
        configure_win_length(win_length)
    controller.board_size = board_size
    controller.mode = mode
    controller.win_length = win_length
    controller.board_model = restored_board
    controller.current_player = current_player
    controller.winner = winner
    controller.game_over = game_over
    controller.is_draw = is_draw
    return True
