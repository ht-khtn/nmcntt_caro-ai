import copy

from game import DIRECTIONS, EMPTY, get_consecutive_cells, has_won, is_full


class Count:
    def count_line(self, board, row, column, symbol, dr, dc):
        """Dùng chung hàm dò chuỗi của luật chơi để tránh lặp lại cách quét ô."""
        return len(
            get_consecutive_cells(board, row, column, symbol, dr, dc)
        )

    def count_both_directions(self, board, row, column, symbol, dr, dc):
        backward = self.count_line(board, row, column, symbol, -dr, -dc)
        forward = self.count_line(board, row, column, symbol, dr, dc)
        return backward + forward - 1

    def count_open_and_end(self, board, row, column, symbol, dr, dc):
        open_ends = 0
        total_rows = len(board)
        total_columns = len(board[0])

        backward_count = self.count_line(board, row, column, symbol, -dr, -dc)
        backward_row = row - backward_count * dr
        backward_column = column - backward_count * dc

        forward_count = self.count_line(board, row, column, symbol, dr, dc)
        forward_row = row + forward_count * dr
        forward_column = column + forward_count * dc

        if 0 <= backward_row < total_rows and 0 <= backward_column < total_columns:
            if board[backward_row][backward_column] == EMPTY:
                open_ends += 1
        if 0 <= forward_row < total_rows and 0 <= forward_column < total_columns:
            if board[forward_row][forward_column] == EMPTY:
                open_ends += 1

        return open_ends


class Evaluate:
    def __init__(self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
        self.counter = Count()

    def order_moves(self,board,available_moves,symbol):
        scored_moves = []
        for row, col in available_moves:
            score=self.evaluate_move    (board,row,col,symbol)
            scored_moves.append((score,(row,col)))
        scored_moves.sort(key=lambda score_move: score_move[0],reverse=True)
        return scored_moves
        
    #danh gia the co
    def evaluate_position(self, board, symbol):
        score = 0
        for row in range(len(board)):
            for col in range(len(board[row])):
                if board[row][col] != symbol:
                    continue

                for dr, dc in DIRECTIONS:
                    previous_row = row - dr
                    previous_col = col - dc
                    if (
                        0 <= previous_row < len(board)
                        and 0 <= previous_col < len(board[row])
                        and board[previous_row][previous_col] == symbol
                    ):
                        continue

                    line_length = self.counter.count_both_directions(
                        board, row, col, symbol, dr, dc
                    )
                    open_ends = self.counter.count_open_and_end(
                        board, row, col, symbol, dr, dc
                    )
                    score += self.get_line_score(line_length, open_ends)
        return score
        
    def get_line_score(self, length, open_ends):
        scores = {
            1: (10, 1),
            2: (200, 50),
            3: (5000, 500),
            4: (100000, 10000)
        }

        if length >= self.win_length:
            return 1000000

        if length not in scores or open_ends == 0:
            return 0

        return scores[length][2-open_ends]
    
    def evaluate_board(self, board):
        """Dùng luật thắng và kiểm tra bàn đầy đã được dùng chung trong module game."""
        if has_won(board, self.Computer, self.win_length):
            return 1000000
        if has_won(board, self.Player, self.win_length):
            return -1000000
        if is_full(board):
            return 0
        return None

    def evaluate_heuristic(self, board):
        result = self.evaluate_board(board)
        if result is not None:
            return result
        computer_score = self.evaluate_position(board, self.Computer)
        player_score = self.evaluate_position(board, self.Player)
        return computer_score - player_score
    #tiem nang cua 1 buoc di
    def evaluate_move(self, board, row, column, symbol):
        best_length = 0
        best_open_ends = 0
        copy_board = copy.deepcopy(board)
        copy_board[row][column] = symbol
        for dr, dc in DIRECTIONS:
            line_length = self.counter.count_both_directions(
                copy_board, row, column, symbol, dr, dc
            )
            open_ends = self.counter.count_open_and_end(
                copy_board, row, column, symbol, dr, dc
            )

            if best_length < line_length or (
                line_length == best_length and best_open_ends  < open_ends
            ):
                best_length = line_length
                best_open_ends = open_ends
        if best_length >= self.win_length:
            return 1000000000000000
        return (100 ** (best_length - 1)) * (best_open_ends + 1)
    
