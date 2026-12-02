import random
import time

import game as Game
import minimax
import random

import matplotlib.pyplot as plt

class Counter:
    def __init__(self):
        self.states = 0
        self.moves = 0
    def __repr__(self):
        return f"Number of states expanded: {self.states}"


if __name__ == "__main__":
    # game = game.UltimateTicTacToe()
    # # simple random game just to see that things are working
    # while not game.isGameOver():
    #     board, square = random.choice(game.getAvailableMoves())
    #     print(f"{'X' if game.player == 0 else 'O'}: board {board}, square {square}")
    #     game.makeMove(board, square)
    #     print(game)
    #     print(game.h1())
    # print(game)
    # print("Result:", {0b01: "X wins", 0b10: "O wins", 0b11: "draw"}[game.result])
    
    counts = []
    for n in range(2,10):

        c = Counter()
        for _ in range(10):
            game = Game.UltimateTicTacToe()
            start = time.perf_counter()
            while not game.isGameOver():
                is_x = game.player == 0
                func = game.h1
                search_start = time.perf_counter()
                
                move = minimax.minimax(game, n, is_x, func, float('-inf'), float('inf'), c)
                search_time = time.perf_counter() - search_start
                c.moves += 1
                board_index, piece_index = move
                game.makeMove(board_index, piece_index)

                # print(f"{'X' if is_x else 'O'}: board: {board_index}, square: {piece_index} ({search_time:.6f}s)")
                # print(game, flush=True)

            print(f"Winner of game of depth {n} was {game.gameWinner}")
            print(f"States expanded: {c.states}, Moves made: {c.moves}, took {time.perf_counter() - start:.6f}s")
        counts.append((c.states/10, c.moves/10))

    plt.figure()
    plt.plot(range(2,10), [x[0] for x in counts], label="States expanded")
    plt.plot(range(2,10), [x[1] for x in counts], label="Moves made")
    plt.xlabel("Depth")
    plt.ylabel("Count")
    plt.yscale("log")
    plt.title("States expanded and moves made vs depth")
    plt.legend()
    plt.savefig("states_vs_depth.png")