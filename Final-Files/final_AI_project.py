import time
from evaluation2 import basic_evaluation, advanced_evaluation


# Return True when either player's six pits are empty
def is_game_over(board):
    ai_empty = True
    player_empty = True

    for i in range(6):
        if board[i] != 0:
            ai_empty = False

    for i in range(7, 13):
        if board[i] != 0:
            player_empty = False

    return ai_empty or player_empty


# Apply a move on the 14-slot board, returning (new_board, extra_turn)
def make_move(board, move, is_ai_turn):
    new_board = board.copy()
    stones = new_board[move]
    new_board[move] = 0
    current = move

    while stones > 0:
        current = (current + 1) % 14
        if is_ai_turn and current == 13:
            continue
        if not is_ai_turn and current == 6:
            continue
        new_board[current] += 1
        stones -= 1

    if current != 6 and current != 13 and new_board[current] == 1:
        if is_ai_turn and 0 <= current <= 5:
            opposite = 12 - current
            if new_board[opposite] > 0:
                captured = new_board[current] + new_board[opposite]
                new_board[6] += captured
                new_board[current] = 0
                new_board[opposite] = 0
        elif not is_ai_turn and 7 <= current <= 12:
            opposite = 12 - current
            if new_board[opposite] > 0:
                captured = new_board[current] + new_board[opposite]
                new_board[13] += captured
                new_board[current] = 0
                new_board[opposite] = 0

    extra_turn = False
    if is_ai_turn and current == 6:
        extra_turn = True
    elif not is_ai_turn and current == 13:
        extra_turn = True

    if is_game_over(new_board):
        for i in range(6):
            new_board[6] += new_board[i]
            new_board[i] = 0
        for i in range(7, 13):
            new_board[13] += new_board[i]
            new_board[i] = 0
        extra_turn = False

    return new_board, extra_turn


# Return indices of all non-empty pits for the active side
def get_valid_moves(board, is_ai_turn):
    moves = []
    if is_ai_turn:
        for i in range(6):
            if board[i] > 0:
                moves.append(i)
    else:
        for i in range(7, 13):
            if board[i] > 0:
                moves.append(i)
    return moves


# Minimax search with move ordering and Alpha-Beta pruning
def alpha_beta(board, depth, alpha, beta, is_ai_turn, counter, use_advanced=False):
    eval_fn = advanced_evaluation if use_advanced else basic_evaluation
    counter[0] += 1

    if depth <= 0 or is_game_over(board):
        return None, eval_fn(board, 0)

    moves = get_valid_moves(board, is_ai_turn)
    if len(moves) == 0:
        return None, eval_fn(board, 0)

    move_scores = []
    for move in moves:
        new_board, extra_turn = make_move(board, move, is_ai_turn)
        score = eval_fn(new_board, 0)
        move_scores.append((score, move))

    move_scores.sort(reverse=is_ai_turn)
    moves = [move for score, move in move_scores]

    if is_ai_turn:
        best_score = float('-inf')
        best_move = None
        for move in moves:
            new_board, extra_turn = make_move(board, move, True)
            next_turn = True if extra_turn else False
            child_move, score = alpha_beta(
                new_board, depth - 1, alpha, beta, next_turn, counter, use_advanced
            )
            if score > best_score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
        return best_move, best_score
    else:
        best_score = float('inf')
        best_move = None
        for move in moves:
            new_board, extra_turn = make_move(board, move, False)
            next_turn = False if extra_turn else True
            child_move, score = alpha_beta(
                new_board, depth - 1, alpha, beta, next_turn, counter, use_advanced
            )
            if score < best_score:
                best_score = score
                best_move = move
            beta = min(beta, best_score)
            if beta <= alpha:
                break
        return best_move, best_score


# Run Alpha-Beta from the root for either player (0 or 1) and return the best pit index
def get_best_move(board, depth, counter, use_advanced=False, ai_player=0):
    work_board = board[7:] + board[:7] if ai_player == 1 else board
    moves = get_valid_moves(work_board, True)
    if not moves:
        return None

    best_score = float('-inf')
    best_move = None
    alpha = float('-inf')
    beta = float('inf')

    for move in moves:
        new_board, extra_turn = make_move(work_board, move, True)
        next_turn = True if extra_turn else False
        child_move, score = alpha_beta(
            new_board, depth - 1, alpha, beta, next_turn, counter, use_advanced
        )
        if score > best_score:
            best_score = score
            best_move = move
        alpha = max(alpha, best_score)

    if best_move is not None and ai_player == 1:
        best_move = best_move + 7

    print("AI Best Move:", best_move)
    print("AI Best Score:", best_score)
    return best_move


# Execute Alpha-Beta search and return (best_move, execution_time, visited_nodes)
def calculate_time(board, depth, use_advanced=False, ai_player=0):
    counter = [0]
    start_time = time.perf_counter()
    best_move = get_best_move(board, depth, counter, use_advanced, ai_player)
    execution_time = time.perf_counter() - start_time

    print("Total Nodes Visited:", counter[0])
    print("Execution Time:", execution_time, "seconds")
    return best_move, execution_time, counter[0]
