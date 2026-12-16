from game import Board, DEFAULT_BOARD_SIZE
from game.rules import check_win
class Selfplay:
    def __init__(self,teacher,student,win_length):
        self.teacher = teacher
        self.student =student
        self.win_length = win_length
        self.gamestates=[]

    def play(self):
        self.gamestates.clear()
        board = Board(DEFAULT_BOARD_SIZE)
        while True:
            board_state=board.get_board()
            t_move = self.teacher.teacher_choose_move(board_state)
            if t_move is None:
                return None
            if not board.place_move(t_move[0], t_move[1],1):
                return None
            self.gamestates.append((board.get_board(),2))
            if check_win(board.get_board(), t_move[0], t_move[1], 1, self.win_length):
                return 1
            if board.is_full():
                return None
            board_state=board.get_board()
            s_move = self.student.choose_move(board_state)
            if s_move is None:
                return None
            if not board.place_move(s_move[0], s_move[1],2):
                return None
            self.gamestates.append((board.get_board(),1))
            if check_win(board.get_board(), s_move[0], s_move[1], 2,self.win_length):
                return 2
            if board.is_full():
                return None
