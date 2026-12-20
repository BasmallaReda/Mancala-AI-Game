Python 3.13.13 (tags/v3.13.13:01104ce, Apr  7 2026, 19:25:48) [MSC v.1944 64 bit (AMD64)] on win32
Enter "help" below or click "Help" above for more information.
>>> 
... import time
... 
... # CHECK IF GAME IS OVER
... def is_game_over(board):
...     ai_empty = True
...     player_empty = True
... 
...     for i in range(6):
...         if board[i] != 0:
...             ai_empty = False
... 
...     for i in range(7, 13):
...         if board[i] != 0:
...             player_empty = False
... 
...     return ai_empty or player_empty
... 
... 
... 
... # MAKE A MOVE
... 
... def make_move(board, move, is_ai_turn):
... 
...     new_board = board.copy()
... 
...     stones = new_board[move]
...     new_board[move] = 0
... 
...     current = move
... 
...     # Distribute stones
...     while stones > 0:
... 
...         current = (current + 1) % 14
... 
...         # AI skips player's store
...         if is_ai_turn and current == 13:
...             continue
... 
...         # Player skips AI's store
...         if not is_ai_turn and current == 6:
...             continue
... 
...         new_board[current] += 1
...         stones -= 1
... 
...     # CAPTURE RULE(takes the opposite stones if last stone in empty slot)
    if current != 6 and current != 13:

        if new_board[current] == 1:

            # AI captures from its own side
            if is_ai_turn and 0 <= current <= 5:

                opposite = 12 - current

                if new_board[opposite] > 0:

                    captured = (
                        new_board[current] +
                        new_board[opposite]
                    )

                    new_board[6] += captured

                    new_board[current] = 0
                    new_board[opposite] = 0

            # Player captures from its own side
            elif not is_ai_turn and 7 <= current <= 12:

                opposite = 12 - current

                if new_board[opposite] > 0:

                    captured = (
                        new_board[current] +
                        new_board[opposite]
                    )

                    new_board[13] += captured

                    new_board[current] = 0
                    new_board[opposite] = 0

    
    # EXTRA TURN 
    extra_turn = False

    if is_ai_turn and current == 6:
        extra_turn = True

    elif not is_ai_turn and current == 13:
        extra_turn = True

    
    # END GAME

    if is_game_over(new_board):

        # Move remaining AI stones to AI store
        for i in range(6):
            new_board[6] += new_board[i]
            new_board[i] = 0

        # Move remaining player stones to player store
        for i in range(7, 13):
            new_board[13] += new_board[i]
            new_board[i] = 0

        # Game ended, so no extra turn
        extra_turn = False

    return new_board, extra_turn



# GET VALID MOVES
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



# EVALUATION FUNCTION


def evaluate_board(board):

    ai_score = board[6]
    player_score = board[13]

    ai_stones = 0
    player_stones = 0

    # Count AI stones
    for i in range(6):
        ai_stones += board[i]

    # Count player stones
    for i in range(7, 13):
        player_stones += board[i]

    ai_total = ai_score + ai_stones
    player_total = player_score + player_stones

    return ai_total - player_total



# ALPHA-BETA PRUNING
# RETURNS BEST MOVE AND SCORE


def alpha_beta(board, depth, alpha, beta,
               is_ai_turn, counter):

    # Count visited nodes
    counter[0] += 1

    # Stop searching
    if depth == 0 or is_game_over(board):
        return None, evaluate_board(board)

    # Get valid moves
    moves = get_valid_moves(board, is_ai_turn)

    if len(moves) == 0:
        return None, evaluate_board(board)

    # MOVE ORDERING
    
    move_scores = []

    for move in moves:

        new_board, extra_turn = make_move(
            board, move, is_ai_turn
        )

        score = evaluate_board(new_board)

        move_scores.append((score, move))

    # AI: highest score first
    # Player: lowest score first
    move_scores.sort(reverse=is_ai_turn)

    moves = [move for score, move in move_scores]

    # AI TURN: MAXIMIZING

    if is_ai_turn:

        best_score = float('-inf')
        best_move = None

        for move in moves:

            new_board, extra_turn = make_move(
                board, move, True
            )

            next_turn = True if extra_turn else False

            child_move, score = alpha_beta(
                new_board,
                depth - 1,
                alpha,
                beta,
                next_turn,
                counter
            )

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)

            # Alpha-Beta Pruning
            if beta <= alpha:
                break

        return best_move, best_score

 
    # PLAYER TURN: MINIMIZING

    else:

        best_score = float('inf')
        best_move = None

        for move in moves:

            new_board, extra_turn = make_move(
                board, move, False
            )

            next_turn = False if extra_turn else True

            child_move, score = alpha_beta(
                new_board,
                depth - 1,
                alpha,
                beta,
                next_turn,
                counter
            )

            if score < best_score:
                best_score = score
                best_move = move

            beta = min(beta, best_score)

            # Alpha-Beta Pruning
            if beta <= alpha:
                break

        return best_move, best_score



# GET BEST MOVE

def get_best_move(board, depth, counter):

    moves = get_valid_moves(board, True)

    if not moves:
        return None

    best_score = float('-inf')
    best_move = None

    alpha = float('-inf')
    beta = float('inf')

    for move in moves:

        new_board, extra_turn = make_move(
            board, move, True
        )

        next_turn = True if extra_turn else False

        child_move, score = alpha_beta(
            new_board,
            depth - 1,
            alpha,
            beta,
            next_turn,
            counter
        )

        if score > best_score:
            best_score = score
            best_move = move

        alpha = max(alpha, best_score)

    print("AI Best Move:", best_move)
    print("AI Best Score:", best_score)

    return best_move


# =====================================
# CALCULATE EXECUTION TIME SEPARATELY
# =====================================

def calculate_time(board, depth):

    counter = [0]

    start_time = time.perf_counter()

    best_move = get_best_move(
        board, depth, counter
    )

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    print("Total Nodes Visited:", counter[0])
    print("Execution Time:", execution_time, "seconds")

    return best_move, execution_time



