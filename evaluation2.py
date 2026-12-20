import time
from statistics import median

TERMINAL_WIN_BONUS = 10000.0

ADVANCED_WEIGHTS = {
    "store_diff": 1.00,
    "side_stones_diff": 0.08,
    "mobility_diff": 0.36,
    "extra_turn_diff": 0.68,
    "capture_potential_diff": 0.37,
}

FEATURE_LABELS = {
    "store_diff": "Store lead",
    "side_stones_diff": "Side stones",
    "extra_turn_diff": "Extra-turn options",
    "capture_potential_diff": "Largest capture",
    "mobility_diff": "Mobility",
}


def _read_board(state, player):
    """Convert team board formats to 14 holes and player 0 or 1."""
    board = getattr(state, "board", state)
    if len(board) == 4:
        if [len(row) for row in board] != [6, 1, 6, 1]:
            raise ValueError("Expected two six-pit rows and two single stores.")
        board = [stone_count for row in board for stone_count in row]
        if not hasattr(state, "board"):
            player -= 1
    if len(board) != 14 or player not in (0, 1):
        raise ValueError("Use players 0/1 for flat boards and 1/2 for four rows.")
    return board, player


def evaluate_terminal(state, player):
    """Count the remaining stones in their owners' stores at game end."""
    board, player = _read_board(state, player)
    diff = sum(board[:7]) - sum(board[7:])
    if player == 1:
        diff = -diff
    if diff > 0:
        return TERMINAL_WIN_BONUS + diff
    if diff < 0:
        return -TERMINAL_WIN_BONUS + diff
    return 0.0


def basic_evaluation(state, player):
    """Score a live board by store difference."""
    if hasattr(state, "get_store") and not hasattr(state, "board"):
        return float(state.get_store(player) - state.get_store(1 - player))
    board, player = _read_board(state, player)
    if not any(board[:6]) or not any(board[7:13]):
        return evaluate_terminal(board, player)
    return float(board[6] - board[13] if player == 0 else board[13] - board[6])


def count_side_features(board, player):
    """Count side stones, mobility, store landings and the largest capture."""
    board, player = _read_board(board, player)
    store = 6 if player == 0 else 13
    pits = range(store - 6, store)
    side_stones = 0
    legal_moves = 0
    extra_turns = 0
    largest_capture = 0

    for offset, pit in enumerate(pits):
        stones = board[pit]
        if not stones:
            continue
        side_stones += stones
        legal_moves += 1
        distance = store - pit
        if stones == distance or stones == distance + 13:
            extra_turns += 1

        # The 13 sowing slots start with our six pits and skip the opposing store.
        landing = (offset + stones) % 13
        if landing >= 6 or stones > 13:
            continue
        target = pits[landing]
        if target != pit and board[target] != 0:
            continue
        opposite = board[12 - target]
        if offset + stones >= 13:
            opposite += 1  # The move passed every opposing pit on its way back.
        if opposite:
            largest_capture = max(largest_capture, opposite + 1)

    return side_stones, legal_moves, extra_turns, largest_capture


def _advanced_differences(state, player):
    board, player = _read_board(state, player)
    opponent = 1 - player
    own_stones, own_moves, own_extra, own_capture = count_side_features(board, player)
    opp_stones, opp_moves, opp_extra, opp_capture = count_side_features(board, opponent)

    return {
        "store_diff": board[6] - board[13] if player == 0 else board[13] - board[6],
        "side_stones_diff": own_stones - opp_stones,
        "mobility_diff": own_moves - opp_moves,
        "extra_turn_diff": own_extra - opp_extra,
        "capture_potential_diff": own_capture - opp_capture,
    }


def advanced_evaluation(state, player):
    """Evaluation 1 uses five differences, each calculated as mine minus theirs."""
    board, player = _read_board(state, player)
    if not any(board[:6]) or not any(board[7:13]):
        return evaluate_terminal(board, player)
    score = sum(
        value * ADVANCED_WEIGHTS[feature]
        for feature, value in _advanced_differences(board, player).items()
    )
    return round(score, 2)


def advanced_breakdown(state, player):
    """Return unweighted differences, weighted contributions, and the total."""
    board, player = _read_board(state, player)
    if not any(board[:6]) or not any(board[7:13]):
        return {"features": [], "score": evaluate_terminal(board, player), "terminal": True}
    features = [
        {
            "label": FEATURE_LABELS[feature],
            "difference": difference,
            "weight": ADVANCED_WEIGHTS[feature],
            "contribution": difference * ADVANCED_WEIGHTS[feature],
        }
        for feature, difference in _advanced_differences(board, player).items()
    ]
    score = sum(row["contribution"] for row in features)
    return {"features": features, "score": round(score, 2), "terminal": False}


EVALUATION_FUNCTIONS = {"Basic": basic_evaluation, "Advanced": advanced_evaluation}


def get_evaluator(name):
    """Return the named evaluator."""
    if name not in EVALUATION_FUNCTIONS:
        raise ValueError(f"Unknown evaluation function: {name}")
    return EVALUATION_FUNCTIONS[name]


def time_evaluation_us(state, player, name="Advanced", repeats=5):
    """Median microseconds to score one board, averaged over batches of 1,000."""
    evaluate = get_evaluator(name)
    batch_size = 1000
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        for _ in range(batch_size):
            evaluate(state, player)
        elapsed = time.perf_counter() - start
        samples.append(elapsed * 1_000_000 / batch_size)
    return median(samples)
