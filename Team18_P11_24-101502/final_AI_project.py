import time
from evaluation2 import basic_evaluation, advanced_evaluation


# Check if the game is over
def is_game_over(board):
    for i in range(6):
        if board[i] != 0:
            break
    else:
        return True

    for i in range(7, 13):
        if board[i] != 0:
            break
    else:
        return True

    return False


# Make a move and return the new board and extra turn
def make_move(board, move, is_ai_turn):
    new_board = board.copy()
    stones = new_board[move]
    new_board[move] = 0
    current = move

    # Distribute the stones
    while stones > 0:
        current = (current + 1) % 14

        # Skip the opponent's store
        if (is_ai_turn and current == 13) or (not is_ai_turn and current == 6):
            continue

        new_board[current] += 1
        stones -= 1

    # Capture stones
    if current not in (6, 13) and new_board[current] == 1:

        if is_ai_turn and current in range(6):
            opposite = 12 - current

            if new_board[opposite] > 0:
                new_board[6] += new_board[current] + new_board[opposite]
                new_board[current] = 0
                new_board[opposite] = 0

        elif not is_ai_turn and current in range(7, 13):
            opposite = 12 - current

            if new_board[opposite] > 0:
                new_board[13] += new_board[current] + new_board[opposite]
                new_board[current] = 0
                new_board[opposite] = 0

    # Check if the player gets an extra turn
    extra_turn = (is_ai_turn and current == 6) or (not is_ai_turn and current == 13)

    # Collect remaining stones if the game is over
    if is_game_over(new_board):

        for i in range(6):
            new_board[6] += new_board[i]
            new_board[i] = 0

        for i in range(7, 13):
            new_board[13] += new_board[i]
            new_board[i] = 0

        extra_turn = False

    return new_board, extra_turn


# Get all valid moves
def get_valid_moves(board, is_ai_turn):
    moves = []

    # Select the pits belonging to the current player
    if is_ai_turn:
        start = 0
        end = 6
    else:
        start = 7
        end = 13

    # Add pits that contain stones
    for i in range(start, end):
        if board[i] > 0:
            moves.append(i)

    return moves


# Minimax with Alpha-Beta pruning
def alpha_beta(board, depth, alpha, beta, is_ai_turn, counter, use_advanced=False):

    # Choose the evaluation function
    if use_advanced:
        eval_fn = advanced_evaluation
    else:
        eval_fn = basic_evaluation

    # Count visited boards
    counter[0] += 1

    # Stop searching if depth reaches zero or the game is over
    if depth <= 0 or is_game_over(board):
        return None, eval_fn(board, 0)

    # Get all possible moves
    moves = get_valid_moves(board, is_ai_turn)

    # Evaluate the board if there are no valid moves
    if not moves:
        return None, eval_fn(board, 0)

    # Evaluate possible moves to decide their search order
    move_scores = []

    for move in moves:
        new_board, extra_turn = make_move(board, move, is_ai_turn)
        score = eval_fn(new_board, 0)
        move_scores.append((score, move))

    # AI checks higher scores first
    # Opponent checks lower scores first
    move_scores.sort(reverse=is_ai_turn)

    # Extract the moves from the list
    moves = []

    for score, move in move_scores:
        moves.append(move)

    # Initialize the best score
    if is_ai_turn:
        best_score = float('-inf')
    else:
        best_score = float('inf')

    best_move = None

    # Try all possible moves
    for move in moves:

        new_board, extra_turn = make_move(board, move, is_ai_turn)

        # Decide whose turn comes next
        if extra_turn:
            next_turn = is_ai_turn
        else:
            next_turn = not is_ai_turn

        # Search the next level
        child_move, score = alpha_beta(
            new_board, depth - 1, alpha, beta,
            next_turn, counter, use_advanced
        )

        # We only need the score, not the returned child move

        # AI tries to get the highest score
        if is_ai_turn:
            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)

        # Opponent tries to get the lowest score
        else:
            if score < best_score:
                best_score = score
                best_move = move

            beta = min(beta, best_score)

        # Stop searching unnecessary moves
        if beta <= alpha:
            break

    return best_move, best_score


# Find the best move for the AI and return (best_move, execution_time, visited_nodes)
def get_best_move(board, depth, use_advanced=False, ai_player=0):

    # Start the timer and the visited-nodes counter
    start_time = time.perf_counter()
    counter = [0]

    work_board = board.copy()

    # Rotate the board if the AI is player 1
    if ai_player == 1:
        work_board = board[7:] + board[:7]

    # Get the AI's valid moves
    moves = get_valid_moves(work_board, True)

    if not moves:
        elapsed_time = time.perf_counter() - start_time
        return None, elapsed_time, counter[0]

    best_move = None
    best_score = float('-inf')
    alpha = float('-inf')
    beta = float('inf')

    # Try all possible first moves
    for move in moves:

        new_board, extra_turn = make_move(work_board, move, True)

        # Decide whose turn comes next
        if extra_turn:
            next_turn = True
        else:
            next_turn = False

        # Search the next levels
        child_move, score = alpha_beta(
            new_board, depth - 1, alpha, beta,
            next_turn, counter, use_advanced
        )

        # Keep the move with the highest score
        if score > best_score:
            best_score = score
            best_move = move

        alpha = max(alpha, best_score)

    # Convert the move back to the original board position
    if ai_player == 1:
        best_move += 7

    elapsed_time = time.perf_counter() - start_time
    return best_move, elapsed_time, counter[0]