import game
import random

PRUNING_ENABLED = True
CACHE_ENABLED = True

# Wrapper to just get move
def minimax(board, depth,maximisingPlayer, scoreFunction, alpha, beta, counter):
    col, _ = _minimax(board, depth, maximisingPlayer, scoreFunction, alpha, beta, counter, shuffle_moves=True)
    return col

def orderMoves(validLocations, game, maximising, scoreFunction):
    def moveScore(move):
        prev_state = game.state
        game.makeMove(move[0],move[1])
        score = scoreFunction()
        game.undoMove(prev_state)
        return score

    return sorted(validLocations, key=moveScore, reverse=maximising)

def _minimax(game, depth, maximisingPlayer, scoreFunction, alpha, beta, counter, shuffle_moves=False):
    # validLocations = orderMoves(game.getAvailableMoves(), game, maximisingPlayer, scoreFunction)
    validLocations = game.getAvailableMoves()
    if len(validLocations) == 0:
        return (None, scoreFunction())
    elif depth == 0:
        return (None, scoreFunction())
    if shuffle_moves:
        random.shuffle(validLocations)

    result = game.result
    if result == 0b01:
        return None, float('inf')
    elif result == 0b10:
        return None, float('-inf')
    elif result == 0b11:
        return None, 0

    value = float('-inf') if maximisingPlayer else float('inf')
    best_choice = None

    if CACHE_ENABLED:
        key = (game.state, scoreFunction)
        cached = game.seen.get(key)
        if cached is not None:
            cachedDepth, cachedChoice, cachedValue, flag = cached
            if cachedDepth == depth:
                if (flag == '' or (flag == 'alpha' and cachedValue >= beta)
                or (flag == 'beta' and cachedValue <= alpha)):
                    counter.pruned += 1
                    return cachedChoice, cachedValue

            validLocations.remove(cachedChoice)
            validLocations.insert(0, cachedChoice)

    startAlpha, startBeta = alpha, beta

    for board, square in validLocations:
        prev_state = game.state
        game.makeMove(board, square)
        newScore = _minimax(game, depth - 1, not maximisingPlayer, scoreFunction, alpha, beta, counter)[1]
        game.undoMove(prev_state)
        counter.states += 1

        if maximisingPlayer and (best_choice is None or newScore > value):
            value = newScore
            best_choice = (board, square)
            alpha = max(alpha, value)

        elif not maximisingPlayer and (best_choice is None or newScore < value):
            value = newScore
            best_choice = (board, square)
            beta = min(value, beta)
        if alpha >= beta and PRUNING_ENABLED:
            counter.pruned += 1
            break
    
    if CACHE_ENABLED:
        flag = ''
        if PRUNING_ENABLED and value <= startAlpha:
            flag = 'beta'
        elif PRUNING_ENABLED and value >= startBeta:
            flag = 'alpha'
        game.seen[key] = (depth, best_choice, value, flag)
    return best_choice, value
