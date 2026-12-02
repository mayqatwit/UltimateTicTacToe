import random
import time

import game as Game
import minimax

import matplotlib.pyplot as plt

class Counter:
    def __init__(self):
        self.states = 0
        self.moves = 0
    def __repr__(self):
        return f"Number of states expanded: {self.states}"

if __name__ == "__main__":

    depths = range(2, 6)
    numGames = 10
    configurations = (("Pruning + cache", True, True), ("Cache only", False, True), ("Pruning only", True, False), ("Neither", False, False))
    figure, (statesPlot, movesPlot, timePlot) = plt.subplots(3, 1, sharex=True, figsize=(8, 9), layout="constrained")

    for label, pruning, cache in configurations:
        minimax.PRUNING_ENABLED = pruning
        minimax.CACHE_ENABLED = cache
        states, moves, times = [], [], []

        for depth in depths:
            counter = Counter()
            start = time.perf_counter()

            for trial in range(numGames):
                random.seed(trial)
                game = Game.UltimateTicTacToe()
                
                while not game.isGameOver():
                    scoreFunc = game.h1
                    board, square = minimax.minimax(game, depth, game.player == Game.X, scoreFunc, float("-inf"), float("inf"), counter)
                    game.makeMove(board, square)
                    counter.moves += 1

            averageTime = (time.perf_counter() - start) / numGames
            states.append(counter.states / numGames)
            moves.append(counter.moves / numGames)
            times.append(averageTime)
            print(f"{label}, depth {depth}, {averageTime:.6f}s per game", flush=True)

        statesPlot.plot(depths, states, label=label)
        movesPlot.plot(depths, moves, label=label)
        timePlot.plot(depths, times, label=label)

    statesPlot.set_ylabel("States per game")
    statesPlot.set_yscale("log")
    statesPlot.legend()
    movesPlot.set_ylabel("Moves per game")
    timePlot.set_ylabel("Seconds per game")
    timePlot.set_yscale("log")
    timePlot.set_xlabel("Depth")
    figure.savefig("states_vs_depth.png")
