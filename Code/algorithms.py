import heapq
import time


ROWS = 6
COLS = 7
HUMAN = 1
AI = 2
WIN_SCORE = 1_000_000

LAST_STATS = {
    "visited": 0,
    "pruned": 0,
    "max_depth": 0,
    "elapsed_ms": 0.0,
    "evaluation": 0,
    "algorithm": "",
    "supports_pruning": False,
}


def set_board_size(rows, cols):
    global ROWS, COLS
    if rows < 4 or cols < 4:
        raise ValueError("Board dimensions must be at least 4 x 4.")
    ROWS, COLS = rows, cols


def new_board():
    return tuple(tuple(0 for _ in range(COLS)) for _ in range(ROWS))


def legal_moves(board):
    return [col for col in range(COLS) if board[0][col] == 0]


def drop_piece(board, col, player):
    if player not in (HUMAN, AI) or col < 0 or col >= COLS:
        return None
    if board[0][col] != 0:
        return None
    result = [list(row) for row in board]
    for row in range(ROWS - 1, -1, -1):
        if result[row][col] == 0:
            result[row][col] = player
            return tuple(tuple(line) for line in result)
    return None


def get_winning_line(board):
    directions = ((0, 1), (1, 0), (1, 1), (1, -1))
    for row in range(ROWS):
        for col in range(COLS):
            player = board[row][col]
            if not player:
                continue
            for dr, dc in directions:
                cells = [(row + i * dr, col + i * dc) for i in range(4)]
                if all(
                    0 <= end_row < ROWS and 0 <= end_col < COLS
                    for end_row, end_col in cells
                ) and all(board[end_row][end_col] == player for end_row, end_col in cells):
                    return cells
    return None


def winner(board):
    winning_line = get_winning_line(board)
    if winning_line is None:
        return 0
    row, col = winning_line[0]
    return board[row][col]


def _would_win_on_drop(board, col, player):
    row = ROWS - 1
    while row >= 0 and board[row][col] != 0:
        row -= 1
    if row < 0:
        return False

    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        connected = 1
        for direction in (-1, 1):
            next_row = row + dr * direction
            next_col = col + dc * direction
            while (
                0 <= next_row < ROWS
                and 0 <= next_col < COLS
                and board[next_row][next_col] == player
            ):
                connected += 1
                next_row += dr * direction
                next_col += dc * direction
        if connected >= 4:
            return True
    return False


def _winning_move_count(board, player):
    return sum(
        1 for col in legal_moves(board) if _would_win_on_drop(board, col, player)
    )


def evaluate_window(window, ai_player=AI):
    opponent = HUMAN if ai_player == AI else AI
    ai_count = window.count(ai_player)
    opponent_count = window.count(opponent)
    empty_count = window.count(0)
    if ai_count and opponent_count:
        return 0

    # Open twos and threes reward useful patterns; opponent weights are
    # slightly larger because allowing a threat is more dangerous.
    ai_weights = {1: 1, 2: 12, 3: 80}
    opponent_weights = {1: 1, 2: 14, 3: 95}
    if ai_count:
        return ai_weights[ai_count] if empty_count else 0
    if opponent_count:
        return -opponent_weights[opponent_count] if empty_count else 0
    return 0


def evaluate(board, ai_player=AI):
    """Return a non-terminal position score from ai_player's perspective."""
    opponent = HUMAN if ai_player == AI else AI
    result = winner(board)
    if result == ai_player:
        return WIN_SCORE
    if result and result != ai_player:
        return -WIN_SCORE
    if not legal_moves(board):
        return 0
    score = 0

    # Centre control makes useful four-cell windows available in both directions.
    center_cols = (COLS // 2,) if COLS % 2 else (COLS // 2 - 1, COLS // 2)
    for col in center_cols:
        center = [board[row][col] for row in range(ROWS)]
        score += center.count(ai_player) * 6
        score -= center.count(opponent) * 6

    for row in range(ROWS):
        for col in range(COLS):
            if col + 3 < COLS:
                score += evaluate_window(
                    [board[row][col + i] for i in range(4)], ai_player
                )
            if row + 3 < ROWS:
                score += evaluate_window(
                    [board[row + i][col] for i in range(4)], ai_player
                )
            if row + 3 < ROWS and col + 3 < COLS:
                score += evaluate_window(
                    [board[row + i][col + i] for i in range(4)], ai_player
                )
            if row + 3 < ROWS and col - 3 >= 0:
                score += evaluate_window(
                    [board[row + i][col - i] for i in range(4)], ai_player
                )

    # Explicitly value immediate wins and penalize immediate opponent wins.
    score += _winning_move_count(board, ai_player) * 250
    score -= _winning_move_count(board, opponent) * 300
    return score


def position_score(board, depth_left, ai_player=AI):
    result = winner(board)
    if result == ai_player:
        return WIN_SCORE + depth_left
    if result and result != ai_player:
        return -WIN_SCORE - depth_left
    if not legal_moves(board):
        return 0
    return evaluate(board, ai_player)


def ordered_moves(board, move_ordering=True):
    moves = legal_moves(board)
    if not move_ordering:
        return moves
    return sorted(moves, key=lambda col: abs(COLS // 2 - col))


def _reset_stats(algorithm, supports_pruning=False):
    LAST_STATS.update({
        "visited": 0,
        "pruned": 0,
        "max_depth": 0,
        "elapsed_ms": 0.0,
        "evaluation": 0,
        "algorithm": algorithm,
        "supports_pruning": supports_pruning,
    })


def _finish(move, start_time, evaluation):
    LAST_STATS["elapsed_ms"] = (time.perf_counter() - start_time) * 1000
    LAST_STATS["evaluation"] = evaluation
    return move, evaluation


def _validate_depth(max_depth):
    if not isinstance(max_depth, int) or max_depth < 1:
        raise ValueError("Search depth must be a positive integer.")


def choose_greedy(board, max_depth=None, move_ordering=True, ai_player=AI):
    """Choose the best immediate successor; this does not model opponent replies."""
    _reset_stats("Greedy")
    start = time.perf_counter()
    moves = ordered_moves(board, move_ordering)
    if not moves:
        return _finish(None, start, position_score(board, 0, ai_player))

    best_move = None
    best_score = float("-inf")
    for col in moves:
        child = drop_piece(board, col, ai_player)
        LAST_STATS["visited"] += 1
        LAST_STATS["max_depth"] = 1
        score = position_score(child, 0, ai_player)
        if score > best_score:
            best_score, best_move = score, col
    return _finish(best_move, start, best_score)


def choose_astar(board, max_depth, move_ordering=True, ai_player=AI):
    """Best-first, A*-style search to a depth-limited horizon.

    Turns alternate normally, but the heuristic ranks states from the AI's
    perspective. It does not minimize over every opponent reply like minimax.
    """
    _validate_depth(max_depth)
    _reset_stats("A*")
    start = time.perf_counter()
    moves = ordered_moves(board, move_ordering)
    if not moves:
        return _finish(None, start, position_score(board, 0, ai_player))

    opponent = HUMAN if ai_player == AI else AI
    frontier = []
    sequence = 0
    for col in moves:
        child = drop_piece(board, col, ai_player)
        score = position_score(child, max_depth - 1, ai_player)
        # A* minimizes f(n) = g(n) + h(n): plies travelled plus heuristic cost.
        heuristic_cost = -score / 1000
        path_cost = 1
        heapq.heappush(
            frontier, (path_cost + heuristic_cost, sequence, child, opponent, 1, col)
        )
        sequence += 1

    while frontier:
        _, _, state, side, depth, first_move = heapq.heappop(frontier)
        LAST_STATS["visited"] += 1
        LAST_STATS["max_depth"] = max(LAST_STATS["max_depth"], depth)
        available = ordered_moves(state, move_ordering)
        result = winner(state)
        if result or depth >= max_depth or not available:
            score = position_score(state, max_depth - depth, ai_player)
            return _finish(first_move, start, score)

        for col in available:
            child = drop_piece(state, col, side)
            child_depth = depth + 1
            next_side = HUMAN if side == AI else AI
            score = position_score(child, max_depth - child_depth, ai_player)
            heuristic_cost = -score / 1000
            path_cost = child_depth
            heapq.heappush(
                frontier,
                (
                    path_cost + heuristic_cost,
                    sequence,
                    child,
                    next_side,
                    child_depth,
                    first_move,
                ),
            )
            sequence += 1

    return _finish(None, start, position_score(board, 0, ai_player))


def choose_minimax(board, max_depth, move_ordering=True, ai_player=AI):
    """Return a move and score using the full maximizing/minimizing search."""
    _validate_depth(max_depth)
    _reset_stats("Minimax")
    start = time.perf_counter()
    opponent = HUMAN if ai_player == AI else AI

    def search(state, depth, maximizing):
        LAST_STATS["visited"] += 1
        LAST_STATS["max_depth"] = max(
            LAST_STATS["max_depth"], max_depth - depth
        )
        moves = ordered_moves(state, move_ordering)
        if winner(state) or depth == 0 or not moves:
            return position_score(state, depth, ai_player), None

        best_move = moves[0]
        if maximizing:
            value = float("-inf")
            for col in moves:
                score, _ = search(
                    drop_piece(state, col, ai_player), depth - 1, False
                )
                if score > value:
                    value, best_move = score, col
            return value, best_move

        value = float("inf")
        for col in moves:
            score, _ = search(
                drop_piece(state, col, opponent), depth - 1, True
            )
            if score < value:
                value, best_move = score, col
        return value, best_move

    score, move = search(board, max_depth, True)
    return _finish(move, start, score)


def choose_alphabeta(board, max_depth, move_ordering=True, ai_player=AI):
    """Return a minimax move while pruning branches outside alpha/beta bounds."""
    _validate_depth(max_depth)
    _reset_stats("Alpha-Beta", supports_pruning=True)
    start = time.perf_counter()
    opponent = HUMAN if ai_player == AI else AI

    def search(state, depth, alpha, beta, maximizing):
        LAST_STATS["visited"] += 1
        LAST_STATS["max_depth"] = max(
            LAST_STATS["max_depth"], max_depth - depth
        )
        moves = ordered_moves(state, move_ordering)
        if winner(state) or depth == 0 or not moves:
            return position_score(state, depth, ai_player), None

        best_move = moves[0]
        if maximizing:
            value = float("-inf")
            for move_index, col in enumerate(moves):
                score, _ = search(
                    drop_piece(state, col, ai_player),
                    depth - 1,
                    alpha,
                    beta,
                    False,
                )
                if score > value:
                    value, best_move = score, col
                alpha = max(alpha, value)
                if alpha >= beta:
                    LAST_STATS["pruned"] += len(moves) - move_index - 1
                    break
            return value, best_move

        value = float("inf")
        for move_index, col in enumerate(moves):
            score, _ = search(
                drop_piece(state, col, opponent),
                depth - 1,
                alpha,
                beta,
                True,
            )
            if score < value:
                value, best_move = score, col
            beta = min(beta, value)
            if alpha >= beta:
                LAST_STATS["pruned"] += len(moves) - move_index - 1
                break
        return value, best_move

    score, move = search(
        board, max_depth, float("-inf"), float("inf"), True
    )
    return _finish(move, start, score)


STRATEGIES = {
    "Minimax": choose_minimax,
    "Alpha-Beta": choose_alphabeta,
    "A*": choose_astar,
    "Greedy": choose_greedy,
}

STRATEGY_HELP = {
    "Minimax": "Depth-limited adversarial search; explores every reply.",
    "Alpha-Beta": "Minimax with bounds that prune branches that cannot change the choice.",
    "A*": "Best-first f=g+h search (plies plus negative evaluation); not adversarially optimal.",
    "Greedy": "Chooses the best immediate position; does not search opponent replies.",
}


def run_comparison(board, max_depth, move_ordering=True):
    """Run each strategy on the same immutable board and return measured results."""
    rows = []
    for name in ("Minimax", "Alpha-Beta", "A*", "Greedy"):
        move, evaluation = STRATEGIES[name](
            board, max_depth, move_ordering, ai_player=AI
        )
        stats = dict(LAST_STATS)
        child = drop_piece(board, move, AI) if move is not None else board
        rows.append({
            "algorithm": name,
            "move": None if move is None else move + 1,
            "evaluation": evaluation,
            "visited": stats["visited"],
            "pruned": stats["pruned"] if stats["supports_pruning"] else None,
            "max_depth": stats["max_depth"],
            "elapsed_ms": stats["elapsed_ms"],
            "decision_quality": position_score(child, 0, AI),
        })
    return rows


def build_test_positions(rows=None, cols=None):
    """Create three repeatable legal positions for fair algorithm comparisons."""
    if rows is not None or cols is not None:
        if rows is None or cols is None:
            raise ValueError("Specify both board dimensions.")
        set_board_size(rows, cols)

    center = COLS // 2
    patterns = (
        (center, center - 1, center + 1, center, center - 2, center + 2),
        (0, COLS - 1, 1, COLS - 2, 2, COLS - 3),
        (center, center, center - 1, center + 1, center - 1, center + 1),
    )
    positions = []
    for pattern in patterns:
        board = new_board()
        for turn, col in enumerate(pattern):
            if not 0 <= col < COLS or winner(board):
                break
            board = drop_piece(board, col, AI if turn % 2 == 0 else HUMAN)
        positions.append(board)
    return positions


def run_tournament(first_strategy, second_strategy, depth, rows, cols,
                   games=5, move_ordering=True):
    """Simulate alternating-seat games and return measured per-game and totals."""
    if first_strategy not in STRATEGIES or second_strategy not in STRATEGIES:
        raise ValueError("Choose two available AI strategies.")
    if first_strategy == second_strategy:
        raise ValueError("Choose two different AI configurations.")
    _validate_depth(depth)
    if games < 5:
        raise ValueError("A tournament must contain at least five games.")
    set_board_size(rows, cols)

    game_results = []
    totals = {
        first_strategy: {"wins": 0, "time_ms": 0.0, "decisions": 0, "quality": 0.0},
        second_strategy: {"wins": 0, "time_ms": 0.0, "decisions": 0, "quality": 0.0},
        "draws": 0,
    }

    for game_number in range(games):
        board = new_board()
        first_player = AI if game_number % 2 == 0 else HUMAN
        starting_strategy = (
            first_strategy if game_number % 2 == 0 else second_strategy
        )
        other_player = HUMAN if first_player == AI else AI
        other_strategy = (
            second_strategy if starting_strategy == first_strategy else first_strategy
        )
        player_to_strategy = {
            first_player: starting_strategy,
            other_player: other_strategy,
        }
        game_moves = 0
        current_player = first_player
        while True:
            strategy_name = player_to_strategy[current_player]
            move, _ = STRATEGIES[strategy_name](
                board, depth, move_ordering, ai_player=current_player
            )
            stats = dict(LAST_STATS)
            if move is None or move not in legal_moves(board):
                raise RuntimeError(
                    "{} returned an illegal move in tournament game {}."
                    .format(strategy_name, game_number + 1)
                )
            board = drop_piece(board, move, current_player)
            game_moves += 1
            totals[strategy_name]["time_ms"] += stats["elapsed_ms"]
            totals[strategy_name]["decisions"] += 1
            totals[strategy_name]["quality"] += position_score(
                board, 0, current_player
            )

            result = winner(board)
            if result:
                winning_strategy = player_to_strategy[result]
                totals[winning_strategy]["wins"] += 1
                game_results.append({
                    "game": game_number + 1,
                    "first": starting_strategy,
                    "winner": winning_strategy,
                    "moves": game_moves,
                })
                break
            if not legal_moves(board):
                totals["draws"] += 1
                game_results.append({
                    "game": game_number + 1,
                    "first": starting_strategy,
                    "winner": "Draw",
                    "moves": game_moves,
                })
                break
            current_player = HUMAN if current_player == AI else AI

    summary = {}
    for name in (first_strategy, second_strategy):
        stats = totals[name]
        decisions = stats["decisions"]
        summary[name] = {
            "wins": stats["wins"],
            "losses": totals[second_strategy if name == first_strategy else first_strategy]["wins"],
            "draws": totals["draws"],
            "win_rate": stats["wins"] / games * 100,
            "average_time_ms": stats["time_ms"] / decisions if decisions else 0.0,
            "average_quality": stats["quality"] / decisions if decisions else 0.0,
        }
    return {"games": game_results, "summary": summary, "draws": totals["draws"]}
