import time
from evaluation2 import basic_evaluation, advanced_evaluation


# Return indices of all non-empty pits for the given player (0 or 1)
def get_legal_moves(board, player):
    pits = range(0, 6) if player == 0 else range(7, 13)
    return [i for i in pits if board[i] > 0]


# Apply one move on the 14-slot board, returning (new_board, next_player, extra_turn)
def apply_move(board, player, pit):
    b = list(board)
    stones = b[pit]
    b[pit] = 0
    my_store = 6 if player == 0 else 13
    opp_store = 13 if player == 0 else 6

    idx = pit
    while stones > 0:
        idx = (idx + 1) % 14
        if idx == opp_store:
            continue
        b[idx] += 1
        stones -= 1

    extra_turn = (idx == my_store)
    on_my_side = (0 <= idx <= 5) if player == 0 else (7 <= idx <= 12)
    if not extra_turn and on_my_side and b[idx] == 1:
        opposite = 12 - idx
        if b[opposite] > 0:
            b[my_store] += b[opposite] + 1
            b[idx] = 0
            b[opposite] = 0

    if sum(b[0:6]) == 0 or sum(b[7:13]) == 0:
        b[6] += sum(b[0:6])
        b[13] += sum(b[7:13])
        b[0:6] = [0] * 6
        b[7:13] = [0] * 6
        extra_turn = False

    next_player = player if extra_turn else (1 - player)
    return b, next_player, extra_turn


# Greedy 1-ply agent that picks the immediate highest-scoring move
class GreedyAgent:
    def __init__(self, use_advanced=False):
        self.eval_fn = advanced_evaluation if use_advanced else basic_evaluation
        self.search_depth = 1
        self.nodes_visited = 0
        self.total_nodes_visited = 0
        self.execution_time = 0

    # Evaluate every legal move and return (best_move, execution_time, nodes_visited)
    def choose_move(self, board, player):
        start_time = time.time()
        legal_moves = get_legal_moves(board, player)

        if len(legal_moves) == 0:
            self.nodes_visited = 0
            self.execution_time = time.time() - start_time
            return None, self.execution_time, self.nodes_visited

        best_move = None
        best_score = None
        best_extra_turn = False
        self.nodes_visited = 0

        for pit in legal_moves:
            next_state, _, extra_turn = apply_move(board, player, pit)
            self.nodes_visited += 1
            self.total_nodes_visited += 1
            score = self.eval_fn(next_state, player)

            if best_move is None:
                best_move = pit
                best_score = score
                best_extra_turn = extra_turn
            elif score > best_score:
                best_move = pit
                best_score = score
                best_extra_turn = extra_turn
            elif score == best_score and extra_turn and not best_extra_turn:
                best_move = pit
                best_score = score
                best_extra_turn = extra_turn

        self.execution_time = time.time() - start_time
        return best_move, self.execution_time, self.nodes_visited
