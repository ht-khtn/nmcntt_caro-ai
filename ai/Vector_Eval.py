class Vector:
    def __init__ (self,board,Computer,Player,win_length):
        self.Computer=Computer
        self.Player=Player
        self.board=board
        self.win_length=win_length

    def Line_analyze(self,row,col,symbol,dir):
        dr=dir[0]
        dc=dir[1]
        open_ends=0
        count_back=1
        count_forward=1
        row_size=len(self.board)
        col_size=len(self.board[0])
        r=row+dr
        c=col+dc
        while r<row_size and r>=0 and c<col_size and c>=0:
            if self.board[r][c]==symbol:
                count_forward=count_forward+1
                r=r+dr
                c=c+dc
            else:
                break
        if c<col_size and r<row_size and r>=0 and c>=0 and self.board[r][c]=='-':
            open_ends=open_ends+1
        r=row-dr
        c=col-dc
        while r<row_size and r>=0 and c<col_size and c>=0:
                if self.board[r][c]==symbol:
                    count_back=count_back+1
                    r=r-dr
                    c=c-dc
                else:
                    break
        if c<col_size and r<row_size and r>=0 and c>=0 and self.board[r][c]=='-':
                    open_ends=open_ends+1
        total = count_forward + count_back - 1 
        return total, open_ends

    def Vector_count(self):
        dir=[(1,1),(1,0),(0,1),(1,-1)]
        my_two=0
        my_two_open=0
        my_three=0
        my_three_open=0
        my_four=0
        my_four_open=0
        opp_two=0
        opp_two_open=0
        opp_three=0
        opp_three_open=0
        opp_four=0
        opp_four_open=0
        for rows in range(len(self.board)):
            for cols in range(len(self.board[0])):
                for direct in dir:
                    prev_row=rows-direct[0]
                    prev_col=cols-direct[1]
                    symbol=self.board[rows][cols]
                    if symbol == '-':
                        continue
                    in_board=prev_row>=0 and prev_col>=0 and prev_row<len(self.board) and prev_col<len(self.board[0]) #kiem tra nuoc truoc co lieu co trong ban co hay khong nhe ong hihi
                    if symbol==self.Player and ((in_board and self.board[prev_row][prev_col]!=symbol) or (not in_board)):
                        P_called_vall=self.Line_analyze(rows,cols,symbol,direct)
                        if P_called_vall[0]==2 and P_called_vall[1]==2:
                            opp_two_open=opp_two_open+1
                            opp_two=opp_two+1
                        elif P_called_vall[0]==2:
                            opp_two=opp_two+1
                        #2 block tren la de tang gia tri cua the co 2 o lien tiep
                        elif P_called_vall[0]==3 and P_called_vall[1]==2:
                            opp_three_open=opp_three_open+1
                            opp_three=opp_three+1
                        elif P_called_vall[0]==3:
                            opp_three=opp_three+1
                        #2 block tren la de tang gia tri cua the co 3 o lien tiep
                        elif P_called_vall[0]==4 and P_called_vall[1]==2:
                            opp_four_open=opp_four_open+1
                            opp_four=opp_four+1
                        elif P_called_vall[0]==4:
                            opp_four=opp_four+1
                        #2 block tren la de tang gia tri cua the co 4 o lien tiep
                    elif symbol==self.Computer and ((in_board and self.board[prev_row][prev_col]!=symbol) or (not in_board)):
                        C_called_vall=self.Line_analyze(rows,cols,symbol,direct)
                        if C_called_vall[0]==2 and C_called_vall[1]==2:
                            my_two_open=my_two_open+1
                            my_two=my_two+1
                        elif C_called_vall[0]==2:
                            my_two=my_two+1
                        #2 block tren la de tang gia tri cua the co 2 o lien tiep
                        elif C_called_vall[0]==3 and C_called_vall[1]==2:
                            my_three_open=my_three_open+1
                            my_three=my_three+1
                        elif C_called_vall[0]==3:
                            my_three=my_three+1
                        #2 block tren la de tang gia tri cua the co 3 o lien tiep
                        elif C_called_vall[0]==4 and C_called_vall[1]==2:
                            my_four_open=my_four_open+1
                            my_four=my_four+1
                        elif C_called_vall[0]==4:
                            my_four=my_four+1
                        #2 block tren la de tang gia tri cua the co 4 o lien tiep
        return [my_two,
                my_two_open,
                my_three,
                my_three_open,
                my_four,
                my_four_open,
                opp_two,
                opp_two_open,
                opp_three,
                opp_three_open,
                opp_four,
                opp_four_open] #tra ve 1 list bieu dien trang thai ban co