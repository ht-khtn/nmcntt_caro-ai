import unittest

from game import (
    DIFFICULTY_LEVELS,
    EMPTY,
    PLAYER_AI,
    PLAYER_HUMAN,
    PUZZLES,
    TARGET_PLIES_TIERS,
    TOTAL_PUZZLES,
    PuzzleSession,
    check_win,
    create_puzzle_board,
    get_next_puzzle,
    get_puzzle,
    get_puzzles,
    get_puzzles_by_difficulty,
    get_puzzles_by_plies,
    has_won,
)


class TestPuzzleCatalog(unittest.TestCase):
    def test_total_and_strict_ordering(self):
        self.assertEqual(TOTAL_PUZZLES, 40)
        self.assertEqual(len(PUZZLES), 40)
        self.assertEqual(get_puzzles(), PUZZLES)

        ids = [p.id for p in PUZZLES]
        self.assertEqual(ids, list(range(1, 41)))

        plies = [p.target_plies for p in PUZZLES]
        # Đảm bảo độ khó (số bước) tăng dần và KHÔNG bao giờ quay lại số bước nhỏ hơn.
        self.assertEqual(plies, sorted(plies))
        self.assertEqual(
            plies,
            [3] * 10 + [5] * 10 + [7] * 10 + [9] * 10,
        )

    def test_no_duplicate_boards(self):
        signatures = set()
        for puzzle in PUZZLES:
            min_r = min(r for r, _, _ in puzzle.initial_moves)
            min_c = min(c for _, c, _ in puzzle.initial_moves)
            sig = tuple(
                sorted((r - min_r, c - min_c, p) for r, c, p in puzzle.initial_moves)
            )
            self.assertNotIn(sig, signatures, f"Duplicate board found at puzzle {puzzle.id}")
            signatures.add(sig)

    def test_query_helpers(self):
        self.assertEqual(get_puzzle(1).target_plies, 3)
        self.assertEqual(get_puzzle(40).target_plies, 9)

        with self.assertRaises(ValueError):
            get_puzzle(0)
        with self.assertRaises(ValueError):
            get_puzzle(41)

        for diff in DIFFICULTY_LEVELS:
            items = get_puzzles_by_difficulty(diff)
            self.assertEqual(len(items), 10)
            self.assertTrue(all(p.difficulty == diff for p in items))

        with self.assertRaises(ValueError):
            get_puzzles_by_difficulty("invalid")

        for plies in TARGET_PLIES_TIERS:
            items = get_puzzles_by_plies(plies)
            self.assertEqual(len(items), 10)
            self.assertTrue(all(p.target_plies == plies for p in items))

        with self.assertRaises(ValueError):
            get_puzzles_by_plies(4)

        self.assertEqual(get_next_puzzle(1).id, 2)
        self.assertIsNone(get_next_puzzle(40))
        with self.assertRaises(ValueError):
            get_next_puzzle(99)

        board = create_puzzle_board(1)
        self.assertEqual(board.size, 15)
        self.assertEqual(len(board.move_history), len(get_puzzle(1).initial_moves))

    def test_all_puzzles_have_valid_initial_state_and_exact_solution(self):
        for puzzle in PUZZLES:
            with self.subTest(puzzle_id=puzzle.id):
                self.assertEqual(puzzle.player_to_move, PLAYER_HUMAN)
                self.assertEqual(puzzle.opponent, PLAYER_AI)
                self.assertEqual(puzzle.board_size, 15)
                self.assertEqual(puzzle.win_length, 5)
                self.assertTrue(puzzle.block_both_ends)
                self.assertEqual(len(puzzle.solution), puzzle.target_plies)
                self.assertEqual(puzzle.target_plies % 2, 1)
                self.assertEqual(puzzle.max_player_moves, (puzzle.target_plies + 1) // 2)
                self.assertEqual(puzzle.hint, puzzle.solution[0])

                board = puzzle.build_board()
                self.assertFalse(
                    has_won(
                        board.grid,
                        PLAYER_HUMAN,
                        win_length=puzzle.win_length,
                        block_both_ends=puzzle.block_both_ends,
                    )
                )
                self.assertFalse(
                    has_won(
                        board.grid,
                        PLAYER_AI,
                        win_length=puzzle.win_length,
                        block_both_ends=puzzle.block_both_ends,
                    )
                )

                # Kiểm tra toàn bộ lời giải từng nước không thắng sớm và thắng đúng nước cuối.
                for idx, (r, c) in enumerate(puzzle.solution):
                    player = PLAYER_HUMAN if idx % 2 == 0 else PLAYER_AI
                    self.assertTrue(board.place_move(r, c, player))
                    won = check_win(
                        board.grid,
                        r,
                        c,
                        player,
                        win_length=puzzle.win_length,
                        block_both_ends=puzzle.block_both_ends,
                    )
                    if idx < len(puzzle.solution) - 1:
                        self.assertFalse(won)
                    else:
                        self.assertEqual(player, PLAYER_HUMAN)
                        self.assertTrue(won)

                # Kiểm tra serialize dict.
                data = puzzle.to_dict()
                self.assertEqual(data["id"], puzzle.id)
                self.assertEqual(data["target_plies"], puzzle.target_plies)
                self.assertEqual(len(data["solution"]), puzzle.target_plies)


class TestPuzzleSession(unittest.TestCase):
    def test_solve_all_40_puzzles_via_session(self):
        for puzzle in PUZZLES:
            with self.subTest(puzzle_id=puzzle.id):
                session = PuzzleSession(puzzle)
                self.assertEqual(session.status, "playing")
                self.assertEqual(session.plies_used, 0)
                self.assertEqual(session.plies_remaining, puzzle.target_plies)

                for idx in range(0, len(puzzle.solution), 2):
                    expected_move = puzzle.solution[idx]
                    self.assertEqual(session.get_hint(), expected_move)
                    result = session.make_move(*expected_move)
                    self.assertTrue(result["accepted"])
                    self.assertTrue(result["correct"])
                    self.assertEqual(result["player_move"], expected_move)

                    if idx < len(puzzle.solution) - 1:
                        self.assertEqual(result["status"], "playing")
                        self.assertEqual(result["ai_move"], puzzle.solution[idx + 1])
                        self.assertEqual(result["winning_cells"], [])
                    else:
                        self.assertEqual(result["status"], "solved")
                        self.assertIsNone(result["ai_move"])
                        self.assertGreaterEqual(len(result["winning_cells"]), 5)

                self.assertEqual(session.status, "solved")
                self.assertEqual(session.plies_used, puzzle.target_plies)
                self.assertEqual(session.plies_remaining, 0)
                self.assertEqual(session.player_moves_used, puzzle.max_player_moves)
                self.assertEqual(session.player_moves_remaining, 0)
                self.assertIsNone(session.get_hint())

    def test_wrong_move_undo_and_reset(self):
        puzzle = get_puzzle(11)
        session = PuzzleSession(puzzle)
        board = session.board

        wrong_cell = next(
            (r, c)
            for r in range(puzzle.board_size)
            for c in range(puzzle.board_size)
            if board[r][c] == EMPTY and (r, c) != puzzle.solution[0]
        )

        # Nước sai -> failed
        res = session.make_move(*wrong_cell)
        self.assertTrue(res["accepted"])
        self.assertFalse(res["correct"])
        self.assertEqual(res["status"], "failed")
        self.assertIsNone(res["ai_move"])
        self.assertEqual(session.status, "failed")
        self.assertIsNone(session.get_hint())

        # Đánh thêm khi đã failed -> bị từ chối
        res_after = session.make_move(*puzzle.solution[0])
        self.assertFalse(res_after["accepted"])

        # Undo nước sai -> quay về playing, gợi ý vẫn là nước đầu
        self.assertTrue(session.undo())
        self.assertEqual(session.status, "playing")
        self.assertEqual(session.plies_used, 0)
        self.assertEqual(session.get_hint(), puzzle.solution[0])

        # Đi đúng nước 1 -> AI đáp trả nước 2
        res_ok = session.make_move(*puzzle.solution[0])
        self.assertEqual(res_ok["status"], "playing")
        self.assertEqual(res_ok["ai_move"], puzzle.solution[1])
        self.assertEqual(session.plies_used, 2)
        self.assertEqual(session.player_moves_used, 1)

        # Undo 1 lượt -> gỡ cả nước người và nước AI
        self.assertTrue(session.undo())
        self.assertEqual(session.plies_used, 0)
        self.assertEqual(session.player_moves_used, 0)
        self.assertEqual(session.get_hint(), puzzle.solution[0])
        self.assertFalse(session.undo())

        # Đi đúng rồi reset -> về trạng thái ban đầu
        session.make_move(*puzzle.solution[0])
        session.reset()
        self.assertEqual(session.status, "playing")
        self.assertEqual(session.plies_used, 0)
        self.assertEqual(session.get_hint(), puzzle.solution[0])

    def test_invalid_move_rejected(self):
        puzzle = get_puzzle(1)
        session = PuzzleSession(puzzle)
        occupied_r, occupied_c, _ = puzzle.initial_moves[0]

        res_occ = session.make_move(occupied_r, occupied_c)
        self.assertFalse(res_occ["accepted"])
        self.assertEqual(session.status, "playing")

        res_oob = session.make_move(-1, 0)
        self.assertFalse(res_oob["accepted"])
        self.assertEqual(session.status, "playing")


if __name__ == "__main__":
    unittest.main()
