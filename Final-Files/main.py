import time
import Beam
import ExpectiMax
import final_AI_project
import minimax
from greedy_agent_code import GreedyAgent

HUMAN = 0
AI = 1
HUMAN_STORE = 6
AI_STORE = 13


# Create the standard starting 14-slot Mancala board
def create_board():
    return [4, 4, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]


# Return True when either player's six pits are empty
def is_game_over(board):
    return sum(board[0:6]) == 0 or sum(board[7:13]) == 0


# Move remaining stones on each side into that player's store
def sweep_remaining_stones(board):
    b = list(board)
    b[HUMAN_STORE] += sum(b[0:6])
    b[AI_STORE] += sum(b[7:13])
    b[0:6] = [0] * 6
    b[7:13] = [0] * 6
    return b


# Apply one move on the 14-slot board, handling captures, extra turns, and end sweep
def apply_move(board, player, pit):
    b = list(board)
    stones = b[pit]
    b[pit] = 0
    my_store = HUMAN_STORE if player == HUMAN else AI_STORE
    opp_store = AI_STORE if player == HUMAN else HUMAN_STORE

    idx = pit
    while stones > 0:
        idx = (idx + 1) % 14
        if idx == opp_store:
            continue
        b[idx] += 1
        stones -= 1

    extra_turn = (idx == my_store)

    on_my_side = (0 <= idx <= 5) if player == HUMAN else (7 <= idx <= 12)
    if not extra_turn and on_my_side and b[idx] == 1:
        opposite = 12 - idx
        if b[opposite] > 0:
            b[my_store] += b[opposite] + 1
            b[idx] = 0
            b[opposite] = 0

    if is_game_over(b):
        b = sweep_remaining_stones(b)
        extra_turn = False

    next_player = player if extra_turn else (1 - player)
    return b, next_player, extra_turn


# Print the board in a clear terminal layout with facing pits aligned
def print_board(board):
    ai_pits_reversed = board[7:13][::-1]
    human_pits = board[0:6]
    print("\n" + "=" * 54)
    print("         AI Pits (universal indices 12 -> 7)")
    print("         [12] [11] [10] [ 9] [ 8] [ 7]")
    print("   AI    " + " ".join(f"({s:2d})" for s in ai_pits_reversed))
    print(f"  [{board[AI_STORE]:2d}]                                        [{board[HUMAN_STORE]:2d}]")
    print("         " + " ".join(f"({s:2d})" for s in human_pits) + "   You")
    print("         [ 1] [ 2] [ 3] [ 4] [ 5] [ 6]")
    print("         Your Pits (choose 1 - 6)")
    print("=" * 54)


# Ask the user which AI algorithm to play against
def select_algorithm():
    algorithms = {
        "1": "Minimax",
        "2": "Alpha-Beta",
        "3": "Expectimax",
        "4": "Beam Search",
        "5": "Greedy",
    }
    print("\nSelect AI Algorithm:")
    for key, name in algorithms.items():
        print(f"  {key}. {name}")
    while True:
        choice = input("Enter choice (1-5): ").strip()
        if choice in algorithms:
            return choice, algorithms[choice]
        print("Invalid choice. Please enter a number from 1 to 5.")


# Ask the user whether to use Basic or Advanced evaluation
def select_evaluation_flag():
    print("\nSelect Evaluation Function:")
    print("  1. Basic Evaluation (use_advanced = False)")
    print("  2. Advanced Evaluation (use_advanced = True)")
    while True:
        choice = input("Enter choice (1-2): ").strip()
        if choice == "1":
            return False, "Basic"
        if choice == "2":
            return True, "Advanced"
        print("Invalid choice. Please enter 1 or 2.")


# Read a positive integer from the terminal with a default value
def prompt_positive_int(prompt_text, default_value):
    while True:
        raw = input(f"{prompt_text} [default {default_value}]: ").strip()
        if raw == "":
            return default_value
        try:
            val = int(raw)
            if val > 0:
                return val
            print("Please enter a positive integer.")
        except ValueError:
            print("Please enter a valid integer.")


# Run the chosen AI algorithm and return (move, execution_time, nodes_visited)
def get_ai_move(algo_choice, board, use_advanced, depth, beam_width, greedy_agent):
    start_time = time.perf_counter()

    if algo_choice == "1":
        result = minimax.get_best_move(board, AI, depth=depth, use_advanced=use_advanced)
        chosen_pit = result["best_move"]
        nodes_visited = result["nodes_visited"]
    elif algo_choice == "2":
        chosen_pit, _, nodes_visited = final_AI_project.calculate_time(
            board, depth, use_advanced=use_advanced, ai_player=AI
        )
    elif algo_choice == "3":
        chosen_pit, _, nodes_visited = ExpectiMax.Expectimax(
            board, AI, AI, depth, use_advanced=use_advanced
        )
    elif algo_choice == "4":
        chosen_pit, _, nodes_visited = Beam.Beam(
            board, AI, AI, depth, beam_width, use_advanced=use_advanced
        )
    else:
        chosen_pit, _, nodes_visited = greedy_agent.choose_move(board, AI)

    execution_time = time.perf_counter() - start_time
    return chosen_pit, execution_time, nodes_visited


# Run the terminal Human vs AI game loop
def main():
    print("======================================================")
    print("             MANCALA - HUMAN VS AI")
    print("======================================================")

    algo_choice, algo_name = select_algorithm()
    use_advanced, eval_name = select_evaluation_flag()

    depth = 4
    beam_width = 5
    if algo_choice in ("1", "2"):
        depth = prompt_positive_int("Enter search depth", 4)
    elif algo_choice == "3":
        depth = prompt_positive_int("Enter search depth", 3)
    elif algo_choice == "4":
        depth = prompt_positive_int("Enter search depth", 3)
        beam_width = prompt_positive_int("Enter beam width", 5)

    greedy_agent = GreedyAgent(use_advanced=use_advanced)
    board = create_board()
    current_player = HUMAN
    ai_move_count = 0
    total_ai_time = 0.0
    total_ai_nodes = 0

    print(f"\nStarting game: You (Player 0) vs {algo_name} AI (Player 1) [{eval_name} Evaluation]")

    while not is_game_over(board):
        print_board(board)

        if current_player == HUMAN:
            print("\nYour turn!")
            while True:
                try:
                    choice = int(input("Choose a pit (1-6): "))
                    pit = choice - 1
                    if pit not in range(0, 6):
                        print("Please choose a number between 1 and 6.")
                        continue
                    if board[pit] == 0:
                        print("That pit is empty. Choose another pit.")
                        continue
                    chosen_pit = pit
                    break
                except ValueError:
                    print("Please enter a valid number.")
        else:
            print(f"\nAI ({algo_name}) is thinking...")
            chosen_pit, exec_time, nodes_visited = get_ai_move(
                algo_choice, board, use_advanced, depth, beam_width, greedy_agent
            )

            if chosen_pit is None:
                print("AI has no legal moves.")
                break

            ai_move_count += 1
            total_ai_time += exec_time
            total_ai_nodes += nodes_visited

            print(f"AI chose pit index {chosen_pit} (AI pit #{chosen_pit - 6})")
            print(f"AI Execution Time: {exec_time:.6f} seconds ({exec_time * 1000:.2f} ms)")
            print(f"Visited Nodes/States: {nodes_visited}")

        board, next_player, extra_turn = apply_move(board, current_player, chosen_pit)

        if extra_turn and not is_game_over(board):
            if current_player == HUMAN:
                print("\nYou earned an extra turn!")
            else:
                print("\nAI earned an extra turn!")

        current_player = next_player

    board = sweep_remaining_stones(board)
    print("\n======================================================")
    print("                    GAME OVER")
    print("======================================================")
    print_board(board)

    human_score = board[HUMAN_STORE]
    ai_score = board[AI_STORE]

    print(f"\nYour Score: {human_score}")
    print(f"AI ({algo_name}) Score: {ai_score}")
    print(f"Total AI Moves: {ai_move_count}")
    print(f"Total AI Visited Nodes/States: {total_ai_nodes}")
    print(f"Total AI Execution Time: {total_ai_time:.6f} seconds")

    if human_score > ai_score:
        print("\nCongratulations! You win!")
    elif ai_score > human_score:
        print(f"\nAI ({algo_name}) wins!")
    else:
        print("\nIt's a draw!")


if __name__ == "__main__":
    main()
