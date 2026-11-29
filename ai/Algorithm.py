import copy


class Count:
    def count_line(self, board, row, column, symbol, dr, dc):         #find countinuous line 1 side
        cnt = 0
        total_rows = len(board)
        total_columns = len(board[0])
        r = row
        c = column
        while r < total_rows and c < total_columns and r >= 0 and c >= 0 and board[r][c] == symbol:
            cnt += 1
            r += dr
            c += dc
        return cnt                 

    def count_both_directions(self, board, row, column, symbol, dr, dc):              #both side
        total = self.count_line(board, row, column, symbol, -dr, -dc) + self.count_line(board, row ,column , symbol, dr, dc) - 1
        return total

    def count_open_and_end(self, board, row, column, symbol, dr, dc):     #count open move after continuous line
        open_ends = 0
        total_rows = len(board)
        total_columns = len(board[0])
    
        backward_count  = self.count_line(board, row, column, symbol, -dr, -dc)
        backward_row  = row - backward_count * dr
        backward_column = column - backward_count * dc 
    
        forward_count   = self.count_line(board, row, column, symbol, dr, dc)
        forward_row   = row + forward_count * dr
        forward_column  = column + forward_count * dc
    
        if backward_row >= 0 and backward_row < total_rows and  backward_column >= 0 and backward_column < total_columns :
            if board[backward_row][backward_column] == '-':
                open_ends += 1
        if forward_row >= 0 and forward_row < total_rows and forward_column >= 0 and forward_column < total_columns :
            if board[forward_row][forward_column] == '-':
                open_ends += 1
    
        return open_ends
class Check:
    def __init__(self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
    
    def check_win(self, board, symbol): 
        row = len(board)
        column = len(board[0])

        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1)
        ]
    
        for i in range(row):
            for j in range(column):
                if board[i][j] != symbol:
                    continue

                for dr, dc in directions:

                    end_row = i + (self.win_length - 1) * dr
                    end_col = j + (self.win_length - 1) * dc

                    if (end_row < 0 or end_row >= row or
                        end_col < 0 or end_col >= column):
                        continue

                    count = 0

                    for k in range(self.win_length):
                        r = i + k * dr
                        c = j + k * dc

                        if board[r][c] == symbol:
                            count += 1

                    if count == self.win_length:
                        return True

        return False
    
    def check_full(self, board): 
        for i in range(len(board)):
            if '-' in board[i]: 
                return False
        return True
    
class Evaluate:
    def __init__(self, Computer, Player, win_length):
        self.Computer = Computer
        self.Player = Player
        self.win_length = win_length
        self.counter = Count()
        self.checker = Check(Computer, Player, win_length)

    def evaluate_position(self, board, symbol):
        score = 0
        row = len(board)
        column = len(board[0])

        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1)
        ]
        for i in range(row):
            for j in range (column):
                if board[i][j] != symbol:
                    continue

                for dr, dc in directions:
                    prevrow= i-dr
                    prevcol= j-dc
                    if (prevcol >=0 and prevcol < column) and (prevrow >=0 and prevrow <row) and board[prevrow][prevcol] == symbol:
                        continue
                    line_length=self.counter.count_both_directions(board, i, j, symbol, dr, dc)
                    open_ends=self.counter.count_open_and_end(board, i, j, symbol, dr, dc)
                    score += 10**(line_length-1) * (open_ends+1)
        return score
   
    def evaluate_board (self, board): #maybe delete
        if self.checker.check_win(board, self.Computer):
            return 1000000
        if self.checker.check_win(board, self.Player):
            return -1000000
        if self.checker.check_full(board):
            return 0
        return None

    def evaluate_move(self, board, row, column, symbol):      #point for each move
            best_length=0
            best_open_ends = 0
            copy_board=copy.deepcopy(board)
            copy_board[row][column] = symbol
            directions=[(1,0),
                        (1,1),
                        (0,1),
                        (1,-1)]
            for dr, dc in directions:
            
                line_length=self.counter.count_both_directions(copy_board, row, column, symbol, dr, dc)
                open_ends=self.counter.count_open_and_end(copy_board, row, column, symbol, dr, dc)
            
                if best_length < line_length or (line_length == best_length and best_open_ends < open_ends):
                    best_length = line_length
                    best_open_ends = open_ends
            if best_length >= self.win_length:
                return 1000000000000000
            return (100 ** (best_length - 1)) * (best_open_ends + 1)
