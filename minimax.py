"""
minimax.py — Person 4: Simple Minimax for Mancala (Kalah)

Board layout (14 holes):
  P1 pits: 0..5   | P1 store: 6
  P2 pits: 7..12  | P2 store: 13
"""

import time

P1 = 0
P2 = 1
P1_STORE = 6
P2_STORE = 13


# --- 1. Game Helpers (can be replaced by team's shared game.py in Round 2) ---

def get_legal_moves(board, player):
    pits = range(0, 6) if player == P1 else range(7, 13)
    return [i for i in pits if board[i] > 0]


def is_game_over(board):
    return sum(board[0:6]) == 0 or sum(board[7:13]) == 0


def apply_move(board, player, pit):
    b = list(board)
    stones = b[pit]
    b[pit] = 0

    my_store = P1_STORE if player == P1 else P2_STORE
    opp_store = P2_STORE if player == P1 else P1_STORE

    # Sow stones counterclockwise, skipping opponent's store
    idx = pit
    while stones > 0:
        idx = (idx + 1) % 14
        if idx == opp_store:
            continue
        b[idx] += 1
        stones -= 1

    # Extra turn if last stone lands in own store
    extra_turn = (idx == my_store)

    # Capture if last stone lands in an empty pit on own side
    on_my_side = (0 <= idx <= 5) if player == P1 else (7 <= idx <= 12)
    if not extra_turn and on_my_side and b[idx] == 1:
        opposite = 12 - idx
        if b[opposite] > 0:
            b[my_store] += b[opposite] + 1
            b[idx] = 0
            b[opposite] = 0

    # If one side is empty, sweep remaining stones into their store
    if sum(b[0:6]) == 0 or sum(b[7:13]) == 0:
        b[P1_STORE] += sum(b[0:6])
        b[P2_STORE] += sum(b[7:13])
        b[0:6] = [0] * 6
        b[7:13] = [0] * 6
        extra_turn = False

    next_player = player if extra_turn else (P2 if player == P1 else P1)
    return b, next_player, extra_turn


# --- 2. Basic Evaluation (swap with Person 1's eval_fn in Round 2) ---

def basic_eval(board, player):
    my_store = P1_STORE if player == P1 else P2_STORE
    opp_store = P2_STORE if player == P1 else P1_STORE
    diff = board[my_store] - board[opp_store]

    if is_game_over(board):
        if diff > 0:
            return 10000 + diff
        if diff < 0:
            return -10000 + diff
        return 0

    return diff


# --- 3. Minimax Algorithm (Person 4) ---

def minimax(board, player, depth, root_player, eval_fn, counter):
    counter[0] += 1  # Count visited nodes

    # Stop at depth 0 or game over
    if depth == 0 or is_game_over(board):
        return eval_fn(board, root_player), None

    moves = get_legal_moves(board, player)
    maximizing = (player == root_player)  # Handles extra turns automatically!

    if maximizing:
        best_score = float("-inf")
        best_move = moves[0]
        for pit in moves:
            next_b, next_p, _ = apply_move(board, player, pit)
            score, _ = minimax(next_b, next_p, depth - 1, root_player, eval_fn, counter)
            if score > best_score:
                best_score = score
                best_move = pit
        return best_score, best_move
    else:
        best_score = float("inf")
        best_move = moves[0]
        for pit in moves:
            next_b, next_p, _ = apply_move(board, player, pit)
            score, _ = minimax(next_b, next_p, depth - 1, root_player, eval_fn, counter)
            if score < best_score:
                best_score = score
                best_move = pit
        return best_score, best_move


def get_best_move(board, player, depth=4, eval_fn=basic_eval):
    """Main entry point for easy integration with GUI / Experiments."""
    start = time.perf_counter()
    counter = [0]

    score, best_move = minimax(board, player, depth, player, eval_fn, counter)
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


# --- 4. Quick Test ---

if __name__ == "__main__":
    opening = [4, 4, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]
    print("Opening:", get_best_move(opening, P1, depth=4))

    capture = [2, 1, 0, 1, 1, 0, 5, 1, 1, 1, 7, 1, 1, 5]
    print("Capture:", get_best_move(capture, P1, depth=3))
