import time


def basic_evaluation(state, player):
    if player == 0:
        opponent = 1
    else:
        opponent = 0

    return state.get_store(player) - state.get_store(opponent)  # LINK: Game State get_store(player)


class GreedyAgent:
    def __init__(self, eval_fn=basic_evaluation):  # LINK: Person 1's advanced evaluation function
        self.eval_fn = eval_fn
        self.search_depth = 1

    def choose_move(self, state):
        start_time = time.time()

        player = state.current_player  # LINK: Game State current_player (0 or 1)
        legal_moves = state.get_legal_moves()  # LINK: Game State get_legal_moves()

        if len(legal_moves) == 0:
            return {
                "move": None,
                "score": self.eval_fn(state, player),
                "extra_turn": False,
                "nodes_visited": 0,
                "search_depth": self.search_depth,
                "execution_time": time.time() - start_time,
            }

        best_move = None
        best_score = None
        best_extra_turn = False
        nodes_visited = 0

        for pit in legal_moves:
            result = state.apply_move(pit)  # LINK: Game State apply_move(pit)
            next_state = result.next_state  # LINK: adjust if apply_move returns a tuple (next_state, extra_turn)
            extra_turn = result.extra_turn
            nodes_visited += 1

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

        end_time = time.time()

        return {
            "move": best_move,
            "score": best_score,
            "extra_turn": best_extra_turn,
            "nodes_visited": nodes_visited,
            "search_depth": self.search_depth,
            "execution_time": end_time - start_time,
        }

    def select_move(self, state):
        decision = self.choose_move(state)
        return decision["move"]
