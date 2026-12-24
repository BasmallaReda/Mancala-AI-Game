import time
from evaluation2 import basic_evaluation, advanced_evaluation


# Apply one move on the 14-slot board, including capture, extra turn, and end-game sweep
def play(Board, pit, turn):
    valid_pits = range(0, 6) if turn == 0 else range(7, 13)
    if turn not in (0, 1) or pit not in valid_pits: # error handeling
        return None

    board = Board.copy()
    store_idx = 6 if turn == 0 else 13
    opponent_store = 13 if turn == 0 else 6

    stones = board[pit]
    if stones == 0: #illegal move
        return None

    board[pit] = 0
    idx = pit

    while stones:
        idx = (idx + 1) % 14 #start over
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
        if result is None: #illegal move
            continue

        new_board, last_row, last_pit, extra_turn = result
        next_player = player if extra_turn else (1 - player)
        score = eval_fn(new_board, ai_player)
        successors.append((new_board, next_player, pit, score))

    return successors


# Choose the best move using Beam Search, returning (best_pit, elapsed_time, visited_states)
def Beam(board, player, ai_player, depth, beam_width, use_advanced=False):
    eval_fn = advanced_evaluation if use_advanced else basic_evaluation
    start_time = time.perf_counter()
    counter = 0

    if depth <= 0 or beam_width <= 0 or player != ai_player: #error handeling
        elapsed_time = time.perf_counter() - start_time
        return None, elapsed_time, counter

    beam = [(board, player, None, eval_fn(board, ai_player), 0)]

    for level in range(depth):
        candidates = []

        for current_board, current_player, first_move, old_score, old_priority in beam:
            successors = generate_successors( current_board, current_player, ai_player, use_advanced)

            for new_board, next_player, pit, score in successors:
                counter += 1
                new_first_move = pit if first_move is None else first_move
                priority = score if current_player == ai_player else -score
                candidates.append((new_board, next_player, new_first_move, score, priority))

        if not candidates:
            break

        candidates.sort(key=lambda x: x[4], reverse=True)
        beam = candidates[:beam_width]

    best_pit = beam[0][2] if beam else None
    elapsed_time = time.perf_counter() - start_time
    return best_pit, elapsed_time, counter
