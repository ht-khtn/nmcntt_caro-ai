import copy
from .Algorithm import Evaluate

class Minimax:
    def __init__ (self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
        self.evaluator = Evaluate(Computer, Player, win_length)
        self.heuristic_score = heuristic(Computer, Player, win_length)

    def minimax (self, board, tree_depth, is_maximizing, alpha, beta):#minimax score
        check = self.evaluator.evaluate_board(board)
        if check is not None:
            return check
        
        max_depth = 1
        if (len(board)*len(board[0])>= 100):
            max_depth = 2 
        elif (len(board)*len(board[0])>= 64):
            max_depth = 3
        elif (len(board)*len(board[0])>= 36):
            max_depth = 4
        else:
            max_depth = 5

        if tree_depth>=max_depth:
            return self.heuristic_score.heuristic(board)
        
        available_move = []
        for i in range (len(board)):
            for j in range (len(board[0])):
                if board[i][j] == '-':
                    available_move.append((i,j))
    
        if is_maximizing == True:
            best_score = -float('inf')
            for move in available_move:  
                copy_board=copy.deepcopy(board)
                copy_board[move[0]][move[1]] = self.Computer
                score = self.minimax (copy_board, tree_depth+1, False, alpha, beta)
                if best_score < score:
                    best_score = score
                alpha = max(best_score,alpha)
            
                if alpha>=beta:
                    break  
            return best_score
    
        else:
            worst_score =  float('inf')
            for move in available_move:
                copy_board=copy.deepcopy(board)
                copy_board[move[0]][move[1]] = self.Player
                score = self.minimax (copy_board, tree_depth+1, True, alpha, beta)
                if worst_score > score:
                    worst_score = score
                beta = min(worst_score,beta)
            
                if alpha>=beta:
                    break
            return worst_score
    
     
    def AI_choosen_minimax (self, board):
        alpha= -float('inf')
        beta =  float('inf')
        available_move = []
        for i in range (len(board)):
            for j in range (len(board[0])):
                if board[i][j] == '-' :
                    available_move.append((i,j))
        if not available_move:
            return None
        best_score= -10000000000000000
        best_move = None
        for move in available_move:
            copy_board = copy.deepcopy(board)
            copy_board[move[0]][move[1]]=self.Computer
            score = self.minimax(copy_board, 1, False, alpha, beta)
            if best_score < score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)
        return best_move
    
class heuristic:
    def __init__(self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
        self.evaluator = Evaluate(Computer, Player, win_length)
        

    def heuristic(self, board):
        if self.evaluator.checker.check_win(board, self.Computer):
            return 1000000

        if self.evaluator.checker.check_win(board, self.Player):
            return -1000000

        computer_score = self.evaluator.evaluate_position(board, self.Computer)
        player_score = self.evaluator.evaluate_position(board, self.Player)

        return computer_score - player_score