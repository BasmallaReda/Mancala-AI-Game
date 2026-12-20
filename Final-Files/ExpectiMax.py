import time
from evaluation2 import basic_evaluation, advanced_evaluation


# Apply one move on the 14-slot board, including capture, extra turn, and end-game sweep
def play(Board, pit, turn):
    valid_pits = range(0, 6) if turn == 0 else range(7, 13)
    if turn not in (0, 1) or pit not in valid_pits:
        return None

    board = Board.copy()
    store_idx = 6 if turn == 0 else 13
    opponent_store = 13 if turn == 0 else 6

    stones = board[pit]
    if stones == 0:
        return None

    board[pit] = 0
    idx = pit

    while stones:
        idx = (idx + 1) % 14
        if idx == opponent_store:
            continue
        board[idx] += 1
        stones -= 1

    on_own_side = (0 <= idx <= 5) if turn == 0 else (7 <= idx <= 12)
    if on_own_side and board[idx] == 1:
        opposite_pit = 12 - idx
        if board[opposite_pit] > 0:
            board[store_idx] += board[idx] + board[opposite_pit]
            board[idx] = 0
            board[opposite_pit] = 0

    extra_turn = (idx == store_idx)

    if sum(board[0:6]) == 0 or sum(board[7:13]) == 0:
        board[6] += sum(board[0:6])
        board[13] += sum(board[7:13])
        board[0:6] = [0] * 6
        board[7:13] = [0] * 6
        extra_turn = False

    return board, None, idx, extra_turn


# Generate all legal next boards and their evaluation scores
def generate_successors(board, player, ai_player, use_advanced=False):
    eval_fn = advanced_evaluation if use_advanced else basic_evaluation
    successors = []

    pit_range = range(0, 6) if player == 0 else range(7, 13)
    for pit in pit_range:
        result = play(board, pit, player)
        if result is None:
            continue

        new_board, last_row, last_pit, extra_turn = result
        next_player = player if extra_turn else (1 - player)
        score = eval_fn(new_board, ai_player)
        successors.append((new_board, next_player, pit, score))

    return successors


# Choose the best move using Expectimax, returning (best_pit, elapsed_time, state_count)
def Expectimax(board, player, ai_player, depth, use_advanced=False):
    eval_fn = advanced_evaluation if use_advanced else basic_evaluation
    start_time = time.perf_counter()
    state_count = 0

    # Recursively score MAX nodes for the AI and CHANCE nodes for the opponent
    def search(board, current_player, depth):
        nonlocal state_count
        state_count += 1

        if depth <= 0 or sum(board[0:6]) == 0 or sum(board[7:13]) == 0:
            return eval_fn(board, ai_player)

        successors = generate_successors(board, current_player, ai_player, use_advanced)
        if not successors:
            return eval_fn(board, ai_player)

        if current_player == ai_player:
            best_score = float('-inf')
            for new_board, next_player, pit, score in successors:
                value = search(new_board, next_player, depth - 1)
                best_score = max(best_score, value)
            return best_score
        else:
            total = 0
            for new_board, next_player, pit, score in successors:
                total += search(new_board, next_player, depth - 1)
            return total / len(successors)

    best_pit = None
    best_score = float('-inf')
    successors = generate_successors(board, player, ai_player, use_advanced)

    for new_board, next_player, pit, score in successors:
        value = search(new_board, next_player, depth - 1)
        if value > best_score:
            best_score = value
            best_pit = pit

    elapsed_time = time.perf_counter() - start_time
    return best_pit, elapsed_time, state_count
