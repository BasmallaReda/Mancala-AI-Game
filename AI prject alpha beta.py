
def alpha_beta(board, depth, alpha, beta, is_ai_turn):

    # Check if we reached the maximum depth or the game ended
    if depth == 0 or is_game_over(board):
        return evaluate_board(board)

    # Get all possible moves for the current player
    if is_ai_turn:
        moves = get_valid_moves(board, 0)
    else:
        moves = get_valid_moves(board, 1)

    # Move ordering 
    move_scores = []

    for move in moves:
        new_board = make_move(board, move)
        score = evaluate_board(new_board)
        move_scores.append((score, move))

    move_scores.sort(reverse=is_ai_turn)

    moves = []

    for score, move in move_scores:
        moves.append(move)

    # AI tries to get the highest score
    if is_ai_turn:

        best_score = float('-inf')

        for move in moves:

            new_board = make_move(board, move)

            score = alpha_beta(
                new_board,
                depth - 1,
                alpha,
                beta,
                False
            )

            if score > best_score:
                best_score = score

            if best_score > alpha:
                alpha = best_score

            # Stop checking unnecessary moves
            if beta <= alpha:
                break

        return best_score

    # Opponent tries to get the lowest score
    else:

        best_score = float('inf')

        for move in moves:

            new_board = make_move(board, move)

            score = alpha_beta(
                new_board,
                depth - 1,
                alpha,
                beta,
                True
            )

            if score < best_score:
                best_score = score

            if best_score < beta:
                beta = best_score

            # Stop checking unnecessary moves
            if beta <= alpha:
                break

        return best_score


# Basic evaluation function
def evaluate_board(board):

    ai_score = board[6]
    opponent_score = board[13]

    return ai_score - opponent_score
