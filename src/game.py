import random
OPEN, X_WIN, O_WIN, DRAW = 0b00, 0b01, 0b10, 0b11 # board is open, X wins, O wins, or draw
X, O = 0b0, 0b1 # player ids
ANY_BOARD = 9 # required board bit representation if player can play anywhere

FULL = 0b111111111
WIN_LINES = (
    0b000000111, 0b000111000, 0b111000000, # rows
    0b001001001, 0b010010010, 0b100100100, # columns
    0b100010001, 0b001010100, # diagonals
)

# bits 0-161: nine boards x two 9-bit piece masks (X then O)
# bits 162-179: nine 2-bit board results (OPEN, X_WIN, O_WIN, DRAW)
# bits 180-183: required board (9 = any)
# bit 184: player to move
# bits 185-186: game result
RESULTS_SHIFT = 162
REQUIRED_BOARD_SHIFT = 180
PLAYER_SHIFT = 184
RESULT_SHIFT =185

def hasWin(pieces):
    return any(pieces & line == line for line in WIN_LINES)

class UltimateTicTacToe:
    def __init__(self):
        self.state = ANY_BOARD << REQUIRED_BOARD_SHIFT
        self.seen = {}

    def _get(self, shift, width):
        # get width number of bits starting at shift from the state
        return (self.state >> shift) & ((1 << width) - 1)

    def _set(self, shift, width, value):
        # set width number of bits starting at shift in the state to value
        mask = (1 << width) - 1
        self.state = (self.state & ~(mask << shift)) | (value << shift)

    @property
    def player(self):
        return self._get(PLAYER_SHIFT, 1)

    @property
    def result(self):
        return self._get(RESULT_SHIFT, 2)

    @property
    def requiredBoard(self):
        value = self._get(REQUIRED_BOARD_SHIFT, 4)
        return None if value == ANY_BOARD else value

    @property
    def gameWinner(self):
        return "X" if self.result == X_WIN else ("O" if self.result == O_WIN else "DRAW")

    def pieces(self, board, player):
        # the given players pieces on the given board
        return self._get(9 * (2 * board + player), 9)

    def occupied(self, board):
        # all occupied spaces
        return self.pieces(board, X) | self.pieces(board, O)

    def boardResult(self, board):
        # the result of a given board (OPEN, X_WIN, O_WIN, DRAW)
        return self._get(RESULTS_SHIFT + 2 * board, 2)

    def isGameOver(self):
        return self.result != OPEN

    def getAvailableMoves(self):
        # game is over, no moves available
        if self.isGameOver():
            return []

        # either the player has a required board to play in or they can play in any open board
        if self.requiredBoard is not None:
            boards = [self.requiredBoard]
        else:
            boards = [board for board in range(9) if self.boardResult(board) == OPEN]

        # return all available moves in the required board(s)
        return [(board, square) for board in boards for square in range(9)
                if not (self.occupied(board) >> square) & 1]

    def makeMove(self, board, square):
        previous = self.state
        player = self.player
        updatedBoard = self.pieces(board, player) | (1 << square) # add the move to the player's pieces bits
        self._set(9 * (2 * board + player), 9, updatedBoard) # and set the new bits to the state 

        if hasWin(updatedBoard): # this board is won
            self._set(RESULTS_SHIFT + 2 * board, 2, player + 1)
        elif self.occupied(board) == FULL: # the board is full but no winner
            self._set(RESULTS_SHIFT + 2 * board, 2, DRAW)

        results = [self.boardResult(i) for i in range(9)]
        won = sum(1 << i for i, result in enumerate(results) if result == player + 1)

        if hasWin(won): # the player won the game
            self._set(RESULT_SHIFT, 2, player + 1)
        elif OPEN not in results: # all boards done and no winner
            self._set(RESULT_SHIFT, 2, DRAW)

        # if the board in the position the player played in is open, send the next player there otherwise they can play anywhere
        if results[square] == OPEN:
            nextBoard = square
        else:
            nextBoard = ANY_BOARD

        self._set(REQUIRED_BOARD_SHIFT, 4, nextBoard) # set the next board bits
        self.state ^= 1 << PLAYER_SHIFT # switch players
        return previous

    def undoMove(self, previous):
        self.state = previous

    #heuristics
    def h0(self):
        return random.random() - 0.5

    def h1(self):
        if self.result == DRAW:
            return 0
        elif self.result == X_WIN:
            return float('inf')
        elif self.result == O_WIN:
            return float('-inf')
        
        tally = 0
        for i in range(9):
            boardX = self.pieces(i, 0)
            boardO = self.pieces(i, 1)

            xCenter = boardX & 0b000010000
            xCorner = boardX & 0b101000101
            xEdge = boardX & 0b010101010

            oCenter = boardO & 0b000010000
            oCorner = boardO & 0b101000101
            oEdge = boardO & 0b010101010
            
            xSum = 4 * xCenter.bit_count() + 3 * xCorner.bit_count() + 2 * xEdge.bit_count()
            oSum = 4 * oCenter.bit_count() + 3 * oCorner.bit_count() + 2 * oEdge.bit_count()

            tally += xSum - oSum
        return tally

    #basically the same as h1, but the weighting is also applied to the outer board
    def h2(self):
        if self.result == DRAW:
            return 0
        elif self.result == X_WIN:
            return float('inf')
        elif self.result == O_WIN:
            return float('-inf')
            
        tally = 0
        for i in range(9):
            boardX = self.pieces(i, 0)
            boardO = self.pieces(i, 1)
        
            xCenter = boardX & 0b000010000
            xCorner = boardX & 0b101000101
            xEdge = boardX & 0b010101010
    
            oCenter = boardO & 0b000010000
            oCorner = boardO & 0b101000101
            oEdge = boardO & 0b010101010
                
            xSum = 4 * xCenter.bit_count() + 3 * xCorner.bit_count() + 2 * xEdge.bit_count()
            oSum = 4 * oCenter.bit_count() + 3 * oCorner.bit_count() + 2 * oEdge.bit_count()

            if i == 4:
                tally += 4 * (xSum - oSum)
            elif i in [0,2,6,8]:
                tally += 3 * (xSum - oSum)
            else:
                tally += 2 * (xSum - oSum)
        return tally

    def h3(self):
        score = self.h2()
        # The previous mover gave the current player a free choice of board.
        if self.requiredBoard is None and not self.isGameOver():
            freeChoiceBonus = 64
            if self.player == X: score += freeChoiceBonus  
            else: score -= freeChoiceBonus
        return score

    def h4(self):
        score = self.h3()
        # The previous mover played in the center board.
        if self.requiredBoard == 4:
            centerBoardBonus = 32
            if self.player == X: score += centerBoardBonus  
            else: score -= centerBoardBonus
        return score
    
    def h5(self):
        if self.result == DRAW:
            return 0
        elif self.result == X_WIN:
            return float('inf')
        elif self.result == O_WIN:
            return float('-inf')
            
        # Gather all the outer boards and count wins of each player
        openBoards = x_won = o_won = 0
        for board in range(9):
            result = self.boardResult(board)
            if result == OPEN:
                openBoards |= 1 << board
            elif result == X_WIN:
                x_won |= 1 << board
            elif result == O_WIN:
                o_won |= 1 << board

        playable = openBoards if self.requiredBoard is None else 1 << self.requiredBoard
        score = self.h2()

        # Loop over both players and score based on their pieces, threats, and winning boards
        for player, won, sign in ((X, x_won, 1), (O, o_won, -1)):
            total = 48 * won.bit_count()

            # Count how many lines in the outer board are and how many of those lines are winnable by the player
            # scaled by how many pieces are in the line
            winningBoards = 0
            for line in WIN_LINES:
                if line & (won | openBoards) != line:
                    continue

                claimed = (line & won).bit_count()
                total += (0, 24, 120)[claimed]
                if claimed == 2:
                    winningBoards |= line & openBoards
            
            for board in range(9):
                boardBit = 1 << board
                if not openBoards & boardBit:
                    continue
                
                # count how many lines have two player pieces in a row without a block from an enemy
                pieces = self.pieces(board, player)
                opposing = self.pieces(board, player ^ 1)
                threats = sum((line & pieces).bit_count() == 2 and not line & opposing for line in WIN_LINES)
                total += 12 * threats

                # There is a winnable line on the outer board and a threat on this inner board
                if threats and winningBoards & boardBit:
                    total += 48

                    # The board is also playable for the current player
                    if self.player == player and playable & boardBit:
                        total += 512

            score += sign * total
        return score

    def __str__(self):
        rows = []
        for bigRow in range(3):
            for row in range(3):
                parts = []
                for big_col in range(3):
                    board = bigRow * 3 + big_col
                    cells = []
                    for col in range(3):
                        bit = 1 << (row * 3 + col)
                        cells.append("X" if self.pieces(board, X) & bit else "O" if self.pieces(board, O) & bit else ".")
                    parts.append(" ".join(cells))
                rows.append(" │ ".join(parts))
            if bigRow < 2:
                rows.append("──────┼───────┼──────")
        return "\n".join(rows) + "\n"
