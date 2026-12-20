import time
from evaluation2 import basic_evaluation, advanced_evaluation

P1 = 0
P2 = 1
P1_STORE = 6
P2_STORE = 13


# Return indices of all non-empty pits for the given player
def get_legal_moves(board, player):
    pits = range(0, 6) if player == P1 else range(7, 13)
    return [i for i in pits if board[i] > 0]


# Return True when either player's six pits are empty
def is_game_over(board):
    return sum(board[0:6]) == 0 or sum(board[7:13]) == 0


# Apply one move on the 14-slot board, returning (new_board, next_player, extra_turn)
def apply_move(board, player, pit):
    b = list(board)
    stones = b[pit]
    b[pit] = 0
    my_store = P1_STORE if player == P1 else P2_STORE
    opp_store = P2_STORE if player == P1 else P1_STORE

    idx = pit
    while stones > 0:
        idx = (idx + 1) % 14
        if idx == opp_store:
            continue
        b[idx] += 1
        stones -= 1

    extra_turn = (idx == my_store)

    on_my_side = (0 <= idx <= 5) if player == P1 else (7 <= idx <= 12)
    if not extra_turn and on_my_side and b[idx] == 1:
        opposite = 12 - idx
        if b[opposite] > 0:
            b[my_store] += b[opposite] + 1
            b[idx] = 0
            b[opposite] = 0

    if sum(b[0:6]) == 0 or sum(b[7:13]) == 0:
        b[P1_STORE] += sum(b[0:6])
        b[P2_STORE] += sum(b[7:13])
        b[0:6] = [0] * 6
        b[7:13] = [0] * 6
        extra_turn = False

    next_player = player if extra_turn else (P2 if player == P1 else P1)
    return b, next_player, extra_turn


# Recursive Minimax search returning (best_score, best_move, visited_nodes)
def minimax(board, player, depth, root_player, eval_fn):
    if depth == 0 or is_game_over(board):
        return eval_fn(board, root_player), None, 1

    moves = get_legal_moves(board, player)
    maximizing = (player == root_player)
    nodes = 1

    if maximizing:
        best_score = float("-inf")
        best_move = moves[0]
        for pit in moves:
            next_b, next_p, _ = apply_move(board, player, pit)
            score, _, child_nodes = minimax(next_b, next_p, depth - 1, root_player, eval_fn)
            nodes += child_nodes
            if score > best_score:
                best_score = score
                best_move = pit
        return best_score, best_move, nodes
    else:
        best_score = float("inf")
        best_move = moves[0]
        for pit in moves:
            next_b, next_p, _ = apply_move(board, player, pit)
            score, _, child_nodes = minimax(next_b, next_p, depth - 1, root_player, eval_fn)
            nodes += child_nodes
            if score < best_score:
                best_score = score
                best_move = pit
        return best_score, best_move, nodes


# Entry point returning best move, score, depth, visited nodes, time, and extra turn
def get_best_move(board, player, depth=4, use_advanced=False):
    eval_fn = advanced_evaluation if use_advanced else basic_evaluation
    start = time.perf_counter()
    counter = [0]

    score, best_move, nodes = minimax(board, player, depth, player, eval_fn)
    counter[0] = nodes
    extra_turn = False
    if best_move is not None:
        _, _, extra_turn = apply_move(board, player, best_move)
    time_ms = round((time.perf_counter() - start) * 1000, 2)

    return {
        "best_move": best_move,
        "score": score,
        "depth": depth,
        "nodes_visited": counter[0],
        "time_ms": time_ms,
        "extra_turn": extra_turn,
    }


if __name__ == "__main__":
    opening = [4, 4, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]
    print("Opening:", get_best_move(opening, P1, depth=4))

    capture = [2, 1, 0, 1, 1, 0, 5, 1, 1, 1, 7, 1, 1, 5]
    print("Capture:", get_best_move(capture, P1, depth=3))
