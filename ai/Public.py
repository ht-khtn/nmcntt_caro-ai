import copy
from . import Vector_Eval
from .Model import linear_caro
from game import EMPTY
from .Algorithm import Evaluate
from .Dataset import dataset

class Minimax:
    def __init__(self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
        self.evaluator = Evaluate(Computer, Player, win_length)
        self.model = linear_caro()
        self.game_states = []
        self.dataset= dataset("dataset.json")

    #ong tao ham dua tham so vao ham nay giup tui nha (func 1 trong file tui gui ong roi do)
    #voi func 1 nay thi cu moi 1 nuoc di bat ki neu nguoi choi thi symbol=Player neu AI thi symbol = Computer
    #moi nuoc goi 1 lan voi tham so symbol khac nhau

    def record_game_state (self, board, symbol):
        vector = Vector_Eval.Vector(board, self.Computer, self.Player, self.win_length)
        features = vector.Vector_count()
        self.game_states.append((features,symbol))
    
    #day la func 2 cua ong se tra tham so vao winner va game_draw
    #voi winner la nguoi chien thang// game_draw la the co hoa
    #cai nay ong goi no khi nao ma game ket thuc thoi nhe
    def learn_from_game(self, winner, game_draw):
        target = None
        if game_draw:
            target = 0
        elif self.Computer == winner:
            target = 1
        elif self.Player == winner:
            target = -1
        else:
            return None
        for state,syms in self.game_states:
            self.dataset.add_data(state, target)
        self.dataset.save_to_file()
        self.model.comb(self.dataset.get_data())
        self.game_states.clear()
    #func tren day de tui luu tham so AI nhe ong 

    # tui thêm cái này để controller lấy được win_length từ AI // phai la AI lay chu controller lay lam gi :)))))
    def configure_win_length(self, win_length):
        self.win_length = win_length
        self.evaluator.win_length = win_length

    def minimax(self, board, tree_depth, is_maximizing, alpha, beta):
        terminal_score = self.evaluator.evaluate_board(board)
        if terminal_score is not None:
            if terminal_score > 0:
                return terminal_score - tree_depth

            if terminal_score < 0:
                return terminal_score + tree_depth
            
            return terminal_score
        
        

        max_depth = 1
        if len(board) * len(board[0]) >= 100:
            max_depth = 2
        elif len(board) * len(board[0]) >= 64:
            max_depth = 5
        elif len(board) * len(board[0]) >= 36:
            max_depth = 10
        else:
            max_depth = 50
        if tree_depth >= max_depth:
            vector = Vector_Eval.Vector(board, self.Computer, self.Player, self.win_length)
            features = vector.Vector_count()
            return self.model.predict(features) #self.evaluator.evaluate_heuristic(board)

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
                score = self.minimax(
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
                score = self.minimax(
                    copy_board, tree_depth + 1, True, alpha, beta
                )
                if worst_score > score:
                    worst_score = score
                beta = min(worst_score, beta)

                if alpha >= beta:
                    break
            return worst_score

    def choose_move(self, board):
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
            score = self.minimax(copy_board, 1, False, alpha, beta)
            if best_score < score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)
        return best_move
