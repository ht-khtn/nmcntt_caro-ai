import copy
from .Dataset import dataset
from .Vector_Eval import Vector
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
    
#AI learning class
class Teacher:
    def __init__(self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
        self.evaluator = Evaluate(Computer, Player, win_length)
        self.dataset = dataset("dataset.json")
    def teacher_minimax(self, board, tree_depth, is_maximizing, alpha, beta):
        terminal_score = self.evaluator.evaluate_board(board)
        if terminal_score is not None:
            if terminal_score > 0:
                return terminal_score - tree_depth

            if terminal_score < 0:
                return terminal_score + tree_depth
                    
            return terminal_score
                
    
        max_depth = 1
        if len(board) * len(board[0]) >= 100:
            max_depth = 3
        elif len(board) * len(board[0]) >= 64:
            max_depth = 4
        elif len(board) * len(board[0]) >= 36:
            max_depth = 10
        else:
            max_depth = 50
        if tree_depth >= max_depth:
            target = self.evaluator.evaluate_heuristic(board)        
            return target
        
        available_move = []
        for row in range(len(board)):
            for col in range(len(board[0])):
                if board[row][col] == EMPTY:
                    available_move.append((row, col))
        
        if is_maximizing:
            symbol=self.Computer
            ordered_moves = self.evaluator.order_moves(board, available_move, symbol)
            best_score = -float('inf')
            for _,move in ordered_moves:
                copy_board = copy.deepcopy(board)
                copy_board[move[0]][move[1]] = self.Computer
                score = self.teacher_minimax(
                    copy_board, tree_depth + 1, False, alpha, beta
                )
                if best_score < score:
                    best_score = score
                    alpha = max(best_score, alpha)
    
                if alpha >= beta:
                     break
            return best_score
        
        else:
            symbol=self.Player
            ordered_moves = self.evaluator.order_moves(board, available_move, symbol)
            worst_score = float('inf')
            for _,move in ordered_moves:
                copy_board = copy.deepcopy(board)
                copy_board[move[0]][move[1]] = self.Player
                score = self.teacher_minimax(
                    copy_board, tree_depth + 1, True, alpha, beta
                    )
                if worst_score > score:
                    worst_score = score
                beta = min(worst_score, beta)
    
                if alpha >= beta:
                    break
            return worst_score
        
    def teacher_choose_move(self, board):
            """Chọn một ô trống mà không làm thay đổi bàn cờ đầu vào."""
            # AI sử dụng điều kiện thắng đã được truyền vào khi khởi tạo đối tượng.
            alpha = -float('inf')
            beta = float('inf')
            available_move = []
            for row in range(len(board)):
                for col in range(len(board[0])):
                    if board[row][col] == EMPTY:
                        available_move.append((row, col))
            if not available_move:
                return None
    
            for symbol in (self.Computer, self.Player):
                for move in available_move:
                    if self.evaluator.evaluate_move(board, move[0], move[1], symbol) >= 10**15:
                        return move
    
            # Chấm điểm từng ô trống bằng thuật toán tìm kiếm minimax.
            best_score = -10000000000000000
            best_move = None
            scored_moves = self.evaluator.order_moves(board,available_move,self.Computer)
            for _,move in scored_moves:
                copy_board = copy.deepcopy(board)
                copy_board[move[0]][move[1]] = self.Computer
                score = self.teacher_minimax(copy_board, 1, False, alpha, beta)
                if best_score < score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, best_score)
            return best_move

    def teacher_state_val(self,board, next_player):
        is_maximizing = (next_player== self.Computer)
        alpha = -float('inf')
        beta = float('inf')
        score = self.teacher_minimax(board, 1, is_maximizing, alpha, beta)
        return score
    def data_gen(self, game_state):
        for board, next_player in game_state:
            vector= Vector(board, self.Computer, self.Player, self.win_length)
            features = vector.Vector_count()
            target = self.teacher_state_val(board, next_player)
            self.dataset.add_data(features, target)
        self.dataset.save_to_file()

            

    


