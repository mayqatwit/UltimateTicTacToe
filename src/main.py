import argparse
import random
import time
from concurrent.futures import ProcessPoolExecutor

import game as Game
import minimax

import matplotlib.pyplot as plt

DEPTH = 5

class Counter:
    def __init__(self):
        self.states = 0
        self.moves = 0
        self.pruned = 0
    def __repr__(self):
        return f"Number of states expanded: {self.states}"

def optimizationTest(depths, numGames):
    depths = tuple(depths)
    configurations = (("Pruning + cache", True, True), ("Cache only", False, True), ("Pruning only", True, False), ("Neither", False, False))
    figure, (statesPlot, prunedPlot, timePlot) = plt.subplots(3, 1, sharex=True, figsize=(8, 9), layout="constrained")

    for label, pruning, cache in configurations:
        minimax.PRUNING_ENABLED = pruning
        minimax.CACHE_ENABLED = cache
        states, pruned, times = [], [], []
        testDepths = depths if pruning else [d for d in depths if d <= 5]
        for depth in testDepths:
            counter = Counter()
            start = time.perf_counter()

            for trial in range(numGames):
                random.seed(trial)
                game = Game.UltimateTicTacToe()

                while not game.isGameOver():
                    scoreFunc = game.h1
                    board, square = minimax.minimax(game, depth, game.player == Game.X, scoreFunc, float("-inf"), float("inf"), counter)
                    game.makeMove(board, square)

            averageTime = (time.perf_counter() - start) / numGames
            states.append(counter.states / numGames)
            pruned.append(counter.pruned / numGames)
            times.append(averageTime)
            print(f"{label}, depth {depth}, {averageTime:.6f}s per game", flush=True)
            print(f"{label}, depth {depth}, {counter.states / numGames:.2f} states per game", flush=True)
            print(f"{label}, depth {depth}, {counter.pruned / numGames:.2f} pruned nodes per game", flush=True)

        statesPlot.plot(testDepths, states, label=label)
        prunedPlot.plot(testDepths, pruned, label=label)
        timePlot.plot(testDepths, times, label=label)

    statesPlot.set_ylabel("States per game")
    statesPlot.set_yscale("log")
    statesPlot.legend()
    prunedPlot.set_ylabel("Pruned nodes per game")
    timePlot.set_ylabel("Seconds per game")
    timePlot.set_yscale("log")
    timePlot.set_xlabel("Depth")
    figure.savefig("results/graphs/states_vs_depth.png")

def heuristicComparison(p1Depth, p2Depth, p1Func, p2Func, numGames):
    p1Wins, p2Wins, draws = 0, 0, 0
    for trial in range(numGames):
        random.seed(trial)
        game = Game.UltimateTicTacToe()
        p1Score = p1Func.__get__(game)
        p2Score = p2Func.__get__(game)
        while not game.isGameOver():
            if game.player == Game.X:
                scoreFunc = p1Score
                depth = p1Depth
            else:
                scoreFunc = p2Score
                depth = p2Depth

            board, square = minimax.minimax(game, depth, game.player == Game.X, scoreFunc, float("-inf"), float("inf"), Counter())
            game.makeMove(board, square)

        if game.result == Game.X_WIN:
            p1Wins += 1
        elif game.result == Game.O_WIN:
            p2Wins += 1
        else:
            draws += 1

    print(
        f"Player 1: {p1Wins} wins ({p1Depth}, {p1Func.__name__})\n"
        f"Player 2: {p2Wins} wins ({p2Depth}, {p2Func.__name__})\n"
        f"Draws: {draws}\n",
        flush=True,
    )
    return p1Wins, p2Wins, draws

if __name__ == "__main__":
    # optimizationTest(range(2, 8), 100)
    # heuristics = [
    #     Game.UltimateTicTacToe.h0,
    #     Game.UltimateTicTacToe.h1,
    #     Game.UltimateTicTacToe.h2,
    #     Game.UltimateTicTacToe.h3,
    #     Game.UltimateTicTacToe.h4,
    #     Game.UltimateTicTacToe.h5
    # ]

    # comparisons = [
    #     (3, 3, heuristics[4], heuristics[5], 100),
    #     (4, 4, heuristics[4], heuristics[5], 100),
    #     (5, 5, heuristics[4], heuristics[5], 100),
    #     (6, 6, heuristics[4], heuristics[5], 100),
    #     (4, 3, heuristics[4], heuristics[5], 100),
    #     (5, 3, heuristics[4], heuristics[5], 100),
    #     (6, 3, heuristics[4], heuristics[5], 100),
    #     (7, 3, heuristics[4], heuristics[5], 100),
    #     (8, 3, heuristics[4], heuristics[5], 100),
    # ]
    # heuristics = [
    #     Game.UltimateTicTacToe.h0, 
    #     Game.UltimateTicTacToe.h1, 
    #     Game.UltimateTicTacToe.h2,
    #     Game.UltimateTicTacToe.h3, 
    #     Game.UltimateTicTacToe.h4, 
    #     Game.UltimateTicTacToe.h5
    # ]
    # baselineComps = [
    #     (3, 3, heuristics[0], heuristics[2], 100),
    #     (4, 4, heuristics[0], heuristics[2], 100),
    #     (5, 5, heuristics[0], heuristics[2], 100),
    #     (6, 6, heuristics[0], heuristics[2], 100),
    #     (7, 7, heuristics[0], heuristics[2], 100),
    #     (8, 8, heuristics[0], heuristics[2], 100),
    # ]
    # with ProcessPoolExecutor(max_workers=len(baselineComps)) as executor:
    #     results = [executor.submit(heuristicComparison, *comparison) for comparison in baselineComps]
    #     for result in results:
    #         res = result.result()
    game = Game.UltimateTicTacToe()
    while not game.isGameOver():
        print(game)
        if game.player == Game.X:
            print(game.getAvailableMoves())
            board, space = input("Enter board and space (e.g. 0 1): ").split()
            board, space = int(board), int(space)
            game.makeMove(board, space)
        else:
            board, square = minimax.minimax(game, DEPTH, game.player == Game.X, Game.UltimateTicTacToe.h5.__get__(game), float("-inf"), float("inf"), Counter())
            game.makeMove(board, square)
    if game.result == Game.X_WIN:
        print("X wins!")
    elif game.result == Game.O_WIN:
        print("O wins!")