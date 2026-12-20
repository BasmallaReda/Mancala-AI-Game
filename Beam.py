import time
def play(Board, pit, turn):

    if turn not in (1, 2) or pit not in range(6):
        return None

    board = [row.copy() for row in Board]

    player_row = 0 if turn == 1 else 2
    store_row = 1 if turn == 1 else 3
    opponent_store = 3 if turn == 1 else 1

    stones = board[player_row][pit]

    if stones == 0:
        return None

    eligible = [0, 1, 2] if turn == 1 else [2, 3, 0]

    board[player_row][pit] = 0

    ind = 0
    pit += 1

    last_row = player_row
    last_pit = pit - 1

    while stones:

        row = eligible[ind]

        if row == opponent_store or pit >= len(board[row]):
            ind = (ind + 1) % len(eligible)
            pit = 0
            continue

        board[row][pit] += 1
        stones -= 1

        last_row = row
        last_pit = pit
        pit += 1

    # Capture rule
    if last_row == player_row and last_pit < 6:

        if board[player_row][last_pit] == 1:

            opposite_pit = 5 - last_pit
            opponent_row = 2 if turn == 1 else 0

            if board[opponent_row][opposite_pit] > 0:

                board[store_row][0] += (
                    board[player_row][last_pit]
                    + board[opponent_row][opposite_pit]
                )

                board[player_row][last_pit] = 0
                board[opponent_row][opposite_pit] = 0

    # Check extra turn
    extra_turn = (last_row == store_row)

    return board, last_row, last_pit, extra_turn

def Evaluate(board, player):

    my_store = 1 if player == 1 else 3
    opponent_store = 3 if player == 1 else 1

    my_stones = board[my_store][0]
    opponent_stones = board[opponent_store][0]

    return my_stones - opponent_stones


def generate_successors(board, player, ai_player):

    successors = []

    for pit in range(6):

        result = play(board, pit, player)

        # Ignore illegal moves
        if result is None:
            continue

        new_board, last_row, last_pit, extra_turn = result

        # Determine who plays next
        if extra_turn:
            next_player = player
        else:
            next_player = 3 - player

        score = Evaluate(new_board, ai_player)

        successors.append((
            new_board,
            next_player,
            pit,
            score
        ))

    return successors

def Beam(board, player, ai_player, depth, beam_width):

    start_time = time.perf_counter()
    counter=0
    if depth <= 0 or beam_width <= 0 or player != ai_player:
        elapsed_time = time.perf_counter() - start_time
        return None, elapsed_time

    # Each state:
    # (board, player_to_move, first_move, score, priority)

    beam = [
        (board, player, None, Evaluate(board, ai_player), 0)
    ]

    for level in range(depth):

        candidates = []

        for current_board, current_player, first_move, old_score, old_priority in beam:

            successors = generate_successors(
                current_board, current_player, ai_player
            )

            for new_board, next_player, pit, score in successors:
                counter+=1

                # Remember the AI's first move
                if first_move is None:
                    new_first_move = pit
                else:
                    new_first_move = first_move

                # Calculate priority
                if current_player == ai_player:
                    priority = score
                else:
                    priority = -score

                candidates.append((
                    new_board,
                    next_player,
                    new_first_move,
                    score,
                    priority
                ))

        if not candidates:
            break

        # Sort by priority, highest first
        candidates.sort(
            key=lambda x: x[4],
            reverse=True
        )

        # Keep only the best K states
        beam = candidates[:beam_width]

    best_pit = beam[0][2] if beam else None

    elapsed_time = time.perf_counter() - start_time

    return best_pit, elapsed_time, counter


# ==========================================
# 5. PRINT BOARD
# ==========================================

def print_board(board):

    # Player 2 sows from index 0 -> 5 going RIGHT-to-LEFT on a real board,
    # so show its row reversed: the pit printed above yours is the one that faces it
    print("\nPlayer 2 pits:", board[2][::-1])
    print("Player 2 store:", board[3][0])

    print("Player 1 pits:", board[0])
    print("Player 1 store:", board[1][0])

def game_over(board):

    # Check if Player 1's pits are empty
    player1_empty = sum(board[0]) == 0

    # Check if Player 2's pits are empty
    player2_empty = sum(board[2]) == 0

    if player1_empty or player2_empty:

        # Collect Player 2's remaining stones
        if player1_empty:
            board[3][0] += sum(board[2])
            board[2] = [0] * 6

        # Collect Player 1's remaining stones
        if player2_empty:
            board[1][0] += sum(board[0])
            board[0] = [0] * 6

        return True

    return False

# ==========================================
# 6. MAIN
# ==========================================

def main():

    GameBoard = [
        [4, 4, 4, 4, 4, 4],
        [0],
        [4, 4, 4, 4, 4, 4],
        [0]
    ]

    human_player = 1
    ai_player = 2

    current_player = 1

    depth = 3
    beam_width = 5

    print("================================")
    print("       MANCALA GAME")
    print("================================")
    print("You are Player 1.")
    print("AI is Player 2.")
    print("Choose a pit from 1 to 6.")

    while True:

        print("\n================================")
        print_board(GameBoard)

        # Check whether the game has ended
        if game_over(GameBoard):
            break

        # ==================================
        # HUMAN TURN
        # ==================================

        if current_player == human_player:

            print("\nYour turn!")

            while True:
                try:
                    chosen_pit = int(input("Choose a pit (1-6): ")) - 1

                    if chosen_pit not in range(6):
                        print("Choose a number between 1 and 6.")
                        continue

                    if GameBoard[0][chosen_pit] == 0:
                        print("This pit is empty. Choose another pit.")
                        continue

                    break

                except ValueError:
                    print("Please enter a valid number.")

        # ==================================
        # AI TURN
        # ==================================

        else:

            print("\nAI is thinking...")

            chosen_pit, elapsed_time, counter = Beam(
                GameBoard,
                current_player,
                ai_player,
                depth,
                beam_width
            )

            if chosen_pit is None:
                print("AI has no legal moves.")
                break

            print("AI chooses pit:", 6 - chosen_pit)   # label matches the reversed display
            print("Thinking time:", elapsed_time, "seconds")
            print("Counter:", counter)

        # ==================================
        # APPLY THE MOVE
        # ==================================

        result = play(
            GameBoard,
            chosen_pit,
            current_player
        )

        if result is None:
            print("Invalid move!")
            break

        GameBoard, last_row, last_pit, extra_turn = result

        # Check for game end after the move
        if game_over(GameBoard):
            continue

        # ==================================
        # EXTRA TURN OR SWITCH PLAYER
        # ==================================

        if extra_turn:

            if current_player == human_player:
                print("\nYou earned an extra turn!")
            else:
                print("\nAI earned an extra turn!")

        else:
            current_player = 3 - current_player

    # ==================================
    # GAME RESULTS
    # ==================================

    print("\n================================")
    print("          GAME OVER")
    print("================================")

    print_board(GameBoard)

    human_score = GameBoard[1][0]
    ai_score = GameBoard[3][0]

    print("\nYour score:", human_score)
    print("AI score:", ai_score)

    if human_score > ai_score:
        print("\nCongratulations! You win!")

    elif ai_score > human_score:
        print("\nAI wins!")

    else:
        print("\nIt's a draw!")


if __name__ == "__main__":
    main()