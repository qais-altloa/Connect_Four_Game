# Connect Four AI Lab

A desktop Connect Four game built with Python and Tkinter, where you play against an AI powered by **four interchangeable search algorithms**: Minimax, Alpha-Beta Pruning, A\*, and Greedy. Beyond just playing, the app doubles as a **laboratory**: it measures each algorithm (nodes visited, nodes pruned, depth reached, execution time) and can compare them side by side or pit them against each other in tournaments.

<p align="center">
  <img src="images/Screenshot%202026-12-19%20205641.png" alt="Connect Four AI Lab main window" width="850">
</p>

---

## Table of Contents

1. [Features](#features)
2. [Screenshots](#screenshots)
3. [Requirements](#requirements)
4. [Getting Started](#getting-started)
5. [How to Play](#how-to-play)
6. [Project Structure](#project-structure)
7. [Team & Work Distribution](#team--work-distribution)
8. [Architecture](#architecture)
9. [The Algorithms](#the-algorithms)
   - [Board representation](#board-representation)
   - [Evaluation function](#evaluation-function)
   - [Move ordering](#move-ordering)
   - [Minimax](#1-minimax)
   - [Alpha-Beta Pruning](#2-alpha-beta-pruning)
   - [A\* Search](#3-a-search)
   - [Greedy](#4-greedy)
   - [Algorithm summary](#algorithm-summary)
10. [Benchmarking Tools](#benchmarking-tools)
11. [Save File Format](#save-file-format)
12. [Configuration Reference](#configuration-reference)
13. [Known Limitations](#known-limitations)
14. [Possible Improvements](#possible-improvements)

---

## Features

- **Four AI strategies** selectable at any time: Minimax, Alpha-Beta, A\*, Greedy
- **Three difficulty levels** that control the AI's search depth (Easy / Medium / Hard)
- **Four board sizes**: 7×6 (classic), 6×5, 8×7, 9×7
- **Live AI statistics** after each AI move: algorithm used, selected column, evaluation score, visited nodes, pruned nodes, maximum depth reached, and execution time
- **Algorithm comparison**: runs all four algorithms on three repeatable positions and shows a metrics table plus bar charts
- **AI tournament**: simulates full games between any two strategies with alternating seats and reports wins, losses, draws, win rate, and average time
- **Save / Load** games as validated JSON files
- **Replay** mode with previous / next / auto-play controls
- **Undo** that rewinds your last move together with the AI's reply
- **Move ordering toggle** so you can observe its effect on pruning
- Winning four is highlighted, and hovering a column previews where your disc will land
- **No third-party dependencies**: standard library only

## Screenshots

### Main game window
The board on the left, with the strategy, difficulty, board size, and game controls in the side panel. The four discs of the winning line are circled in black.

<p align="center">
  <img src="images/Screenshot%202026-12-19%20205641.png" alt="Main game window with a finished game" width="850">
</p>

### Algorithm comparison
All four algorithms run on the same three positions at search depth 2. Minimax and Alpha-Beta return the same evaluation (333295.0), but Alpha-Beta visits roughly half as many nodes (25.7 vs 54.7) by pruning, and finishes faster.

<p align="center">
  <img src="images/Screenshot%202026-12-19%20205716.png" alt="Algorithm comparison table and charts" width="850">
</p>

### AI tournament
Two strategies play full games against each other with alternating seats. The summary shows wins, losses, draws, win rate, and average time per decision.

<p align="center">
  <img src="images/Screenshot%202026-12-19%20205952.png" alt="AI tournament results" width="850">
</p>

## Requirements

- Python **3.8+**
- Tkinter (bundled with the official Python installers for Windows and macOS)

On some Linux distributions Tkinter is a separate package:

```bash
# Debian / Ubuntu
sudo apt install python3-tk
```

> The UI uses the *Segoe UI* font (Windows default). On other systems Tk falls back to a similar system font, so the layout may look slightly different.

## Getting Started

```bash
# 1. Place algorithms.py and game.py in the same folder
# 2. Run the game
python game.py
```

## How to Play

- You play **red** and always move first. The AI plays **yellow**.
- **Click a column** to drop a disc. Discs fall to the lowest free cell.
- Connect **four discs** horizontally, vertically, or diagonally to win. If the board fills up, the game is a draw.
- Use the side panel to pick a strategy, difficulty, and board size. Changing the board size starts a new game.

| Button | What it does |
|---|---|
| New game / Restart / Reset board | Clears the board and starts over |
| Undo turn | Removes your last move and the AI's reply |
| Save game / Load game | Writes or reads a JSON game file |
| Replay game | Opens a step-through viewer for the current game |
| Compare algorithms | Opens the comparison and tournament window |

---

## Project Structure

```
.
├── algorithms.py   # Game logic, evaluation, AI search algorithms, benchmarking
└── game.py         # Tkinter GUI, game flow, save/load, replay, comparison windows
```

## Team & Work Distribution

**(Human Logic), project P9: Connect Four AI.** Line numbers refer to `game.py`.

| Member | Work | Lines in `game.py` |
|---|---|---|
| **Qais Al-Tloa** | Alpha-Beta Pruning (`choose_alphabeta`, shared with Omar); `main()`; core game flow: `__init__`, `_on_click`, `_play`, `_play_ai`, `new_game`, `undo_turn`, `_restore_moves`; integration of everyone's parts | 36-75, 380-396, 411-449, 460-500, 507-527, 1096-1121 |
| **Maya Amr** | Minimax (`choose_minimax`); strategy registry (`STRATEGIES`, `STRATEGY_HELP`); save / load game (`save_game`, `load_game`) | 528-635 |
| **Mark Medhat** | A\* search (`choose_astar`, shared with Abdelrahman); AI tournament (`run_tournament`) and the tournament tab of the comparison window; board drawing (`draw_board`, `_on_canvas_resize`) | 309-379, 859-1020 |
| **Abdelrahman Amr** | A\* search (`choose_astar`, shared with Mark); board rules and win detection; evaluation function and move ordering; hover preview handlers (`_on_motion`, `_on_leave`); AI turn scheduling (`_schedule_ai_turn`, `_cancel_ai_turn`); `restart_game`, `reset_board`; strategy / difficulty / board-size change handlers; UI helper widgets (`_section_label`, `_button`); replay window (`open_replay`) | 292-307, 397-410, 450-459, 501-506, 636-657, 1023-1095 |
| **Ismail Ayman** | Greedy (`choose_greedy`); side panel UI (`_build_ui`) | 76-290 |
| **Omar Mohammed** | Alpha-Beta Pruning (`choose_alphabeta`, shared with Qais); algorithm comparison (`run_comparison`, `build_test_positions`); telemetry helpers (`LAST_STATS`, `_reset_stats`, `_finish`, `_validate_depth`); comparison window setup and comparison tab | 658-858|

Lines 1-34 of `game.py` (imports and colour constants) are shared by the whole team.

## Architecture

The project follows a clean **separation of concerns**: `algorithms.py` knows nothing about the GUI, and `game.py` contains no search logic.

```
┌──────────────────────────────┐        ┌────────────────────────────────────┐
│          game.py             │        │           algorithms.py            │
│  (presentation / controller) │        │       (model / AI engine)          │
│                              │        │                                    │
│  ConnectFourApp              │ calls  │  Board helpers   new_board()       │
│   ├─ draw_board()            ├───────►│                  drop_piece()      │
│   ├─ _on_click()             │        │                  legal_moves()     │
│   ├─ _play_ai()              │        │                  winner()          │
│   ├─ save_game()/load_game() │        │  Evaluation      evaluate()        │
│   ├─ open_replay()           │        │  Strategies      STRATEGIES{}      │
│   └─ open_comparison()       │◄───────┤  Telemetry       LAST_STATS        │
│                              │ stats  │  Benchmarks      run_comparison()  │
│                              │        │                  run_tournament()  │
└──────────────────────────────┘        └────────────────────────────────────┘
```

**Key design decisions**

- **Immutable boards.** A board is a tuple of tuples. `drop_piece` returns a *new* board instead of modifying the old one, which makes search trivially safe (no "undo move" bookkeeping) and lets the GUI, replay, and benchmarks share boards freely.
- **Strategy pattern.** Every algorithm has the same signature, `choose_xxx(board, max_depth, move_ordering, ai_player) -> (move, evaluation)`, and is registered in the `STRATEGIES` dictionary. Adding a new algorithm means writing one function and adding one dictionary entry; the UI picks it up automatically.
- **Perspective-aware search.** Every algorithm takes an `ai_player` argument, so any algorithm can play as either colour. This is what makes tournaments possible.
- **Shared telemetry.** Each algorithm resets and fills the module-level `LAST_STATS` dictionary (`visited`, `pruned`, `max_depth`, `elapsed_ms`, ...). The GUI and benchmarks read it right after a search.

---

## The Algorithms

### Board representation

The board is a `ROWS × COLS` grid stored as a tuple of tuples. Row `0` is the **top** row and row `ROWS-1` is the bottom.

| Value | Meaning |
|---|---|
| `0` | Empty cell |
| `1` (`HUMAN`) | Red disc |
| `2` (`AI`) | Yellow disc |

Core helpers:

| Function | Purpose |
|---|---|
| `new_board()` | Creates an empty board of the current size |
| `legal_moves(board)` | Columns whose top cell is empty |
| `drop_piece(board, col, player)` | Returns a new board with the disc in the lowest free cell, or `None` if the move is invalid |
| `get_winning_line(board)` / `winner(board)` | Scans every cell in four directions (horizontal, vertical, two diagonals) for four in a row; returns the winning cells or the winning player |

---

### Evaluation function

Depth-limited search usually cannot reach the end of the game, so at the search horizon the algorithms need a way to judge a position. That is the job of `evaluate(board, ai_player)`, which returns a score **from the AI's perspective**: positive is good for the AI, negative is good for the opponent.

**1. Terminal positions** (handled by `position_score`)

| Situation | Score |
|---|---|
| AI has won | `+1,000,000 + depth_left` |
| Opponent has won | `-1,000,000 - depth_left` |
| Board full, no winner | `0` |

The `depth_left` term is a deliberate tie-breaker: a win found with more search depth remaining is a *faster* win, so the AI prefers **winning sooner and losing later**.

**2. Heuristic score for non-terminal positions**

The score is the sum of four components:

| Component | How it works |
|---|---|
| **Centre control** | Each disc in the centre column(s) is worth `+6` for the AI and `-6` for the opponent. Central discs take part in more potential fours. For even widths, both middle columns count. |
| **Window scoring** | Every possible group of 4 consecutive cells (a *window*) is scored, in all four directions. See table below. |
| **Own immediate wins** | `+250` for each column where the AI could win on its next move. |
| **Opponent immediate wins** | `-300` for each column where the opponent could win next move. |

**Window scoring** (`evaluate_window`). A window that contains discs of both players is dead (no one can complete it) and scores `0`. Otherwise:

| Discs in window | AI's window | Opponent's window |
|---|---|---|
| 1 | `+1` | `-1` |
| 2 | `+12` | `-14` |
| 3 | `+80` | `-95` |

The opponent weights are intentionally slightly larger than the AI's. Allowing the opponent to build a threat is more dangerous than the AI missing a chance to build its own, so the evaluation makes the AI **mildly defensive**.

Windows are scanned across `ROWS × COLS` start positions, so one evaluation costs roughly `O(ROWS × COLS)`.

---

### Move ordering

`ordered_moves(board, move_ordering)` returns legal columns sorted by **distance from the centre column**, closest first.

```
Columns:   0  1  2  3  4  5  6
Order:     3, 2, 4, 1, 5, 0, 6      (7-column board; ties keep left-to-right order)
```

Why it matters:

- Central moves are statistically the strongest in Connect Four, so they are searched first.
- For **Alpha-Beta** and **A\***, good moves searched first produce tight bounds early and allow more cutoffs. Toggle the *Move ordering* checkbox in the UI and watch the "Pruned nodes" counter change.
- For Minimax it does not change the result, only which of several equally scored moves is chosen first.

---

### 1. Minimax

**Function:** `choose_minimax` | **Type:** adversarial, depth-limited | **Optimal (within depth):** yes

Minimax assumes **both players play perfectly**. It builds a game tree to a fixed depth. On the AI's turns it picks the child with the **highest** score (*maximizing*); on the opponent's turns it assumes the opponent picks the child with the **lowest** score (*minimizing*). Scores bubble up the tree, and the root chooses the move that guarantees the best outcome against best play.

```text
function search(state, depth, maximizing):
    if state is won OR depth == 0 OR no legal moves:
        return position_score(state, depth)

    if maximizing:                       # AI's turn
        best = -∞
        for each move in ordered_moves(state):
            best = max(best, search(after(state, move), depth-1, False))
        return best
    else:                                # opponent's turn
        best = +∞
        for each move in ordered_moves(state):
            best = min(best, search(after(state, move), depth-1, True))
        return best
```

**Complexity:** with branching factor `b` (up to 7 in the classic game) and search depth `d`, Minimax examines up to `O(b^d)` nodes. At depth 5 on a 7-wide board that is on the order of 16,000 leaves; every extra ply multiplies the work by about 7.

**Strengths:** simple, correct, never underestimates the opponent.
**Weaknesses:** explores branches that clearly cannot matter; slows down sharply with depth; blind to anything beyond its horizon.

---

### 2. Alpha-Beta Pruning

**Function:** `choose_alphabeta` | **Type:** adversarial, depth-limited | **Optimal (within depth):** yes, same answer as Minimax

Alpha-Beta is Minimax with **bounds that let it skip branches that cannot influence the final decision**. It tracks two values while searching:

- **α (alpha)**: the best score the maximizer is already guaranteed
- **β (beta)**: the best score the minimizer is already guaranteed

If at any point `α ≥ β`, the current branch can never be reached by rational play, so the remaining sibling moves are skipped (*pruned*).

```text
function search(state, depth, α, β, maximizing):
    if terminal or depth == 0:
        return position_score(state, depth)

    if maximizing:
        best = -∞
        for each move in ordered_moves(state):
            best = max(best, search(after(state, move), depth-1, α, β, False))
            α = max(α, best)
            if α ≥ β: prune remaining moves; break
        return best
    else:
        best = +∞
        for each move in ordered_moves(state):
            best = min(best, search(after(state, move), depth-1, α, β, True))
            β = min(β, best)
            if α ≥ β: prune remaining moves; break
        return best
```

**Pruning statistic.** When a cutoff happens, Alpha-Beta and A\* add the number of *skipped sibling moves* (`len(moves) - move_index - 1`) to the `pruned` counter. This is the "Pruned nodes" value displayed in the UI. It counts avoided branches at the point of the cutoff, not every descendant inside them, so it is a conservative measure of the savings.

**Complexity:** worst case `O(b^d)` (no better than Minimax). With perfect move ordering it falls to about `O(b^(d/2))`, which effectively lets the AI **search twice as deep in the same time**. This is why centre-first move ordering matters.

**Relationship to Minimax:** at the same depth, Alpha-Beta returns the same evaluation as Minimax while visiting fewer nodes. The comparison window lets you verify this directly.

---

### 3. A* (best-first search)

**Function:** `choose_astar` | **Type:** depth-limited best-first search | **Adversarially optimal:** no

A* keeps a priority queue and expands the state with the lowest value of `f(n) = g(n) + h(n)`. Here, `g(n)` is the number of plies travelled and `h(n)` is `-evaluate(state) / 1000`, so the best-ranked heuristic state is expanded first.

The turns in each generated line still alternate normally, but A* does not back up scores with minimax. It does not guarantee a move that is optimal against every opponent reply and can be fooled by tactics beyond or outside the first expanded states.

### 4. Greedy

**Function:** `choose_greedy` | **Type:** one-ply lookahead | **Optimal:** no

Greedy tries every legal move, scores each resulting position with the evaluation function, and plays the best one. It does **not** consider how the opponent will respond. Its search depth is always 1, regardless of the depth setting.

It is extremely fast (at most one evaluation per column) and serves as the **baseline**: it still blocks obvious immediate threats because the evaluation penalizes opponent winning moves, but it cannot plan or see traps coming.

---

### Algorithm summary

| | Minimax | Alpha-Beta | A\* | Greedy |
|---|---|---|---|---|
| **Models opponent replies** | Yes | Yes | No | No |
| **Uses search depth** | Yes | Yes | Yes | No (always 1) |
| **Same score as Minimax** | n/a | Yes | No | Not guaranteed |
| **Pruning** | No | Yes | No | No |
| **Worst-case cost** | `O(b^d)` | `O(b^d)` | `O(b^d)` | `O(b)` |
| **Best-case cost** | `O(b^d)` | `O(b^(d/2))` | Heuristic-dependent | `O(b)` |
| **Best suited for** | Reference / correctness | Strong, efficient play | Heuristic best-first baseline | Baseline / Easy opponent |

---

## Benchmarking Tools

Open them via **Compare algorithms** in the side panel. The window has two tabs.

### Algorithm comparison

Runs all four algorithms on **three repeatable, legal positions** (`build_test_positions`), generated from fixed move patterns so every algorithm faces identical conditions on any board size. Results are averaged and shown as a table and bar charts:

| Metric | Meaning |
|---|---|
| Selected move | The column (1-based) chosen in each of the three positions |
| Evaluation score | Score of the position the search settled on |
| Visited nodes | Number of search nodes examined |
| Pruned nodes | Branches skipped (Alpha-Beta; shown as N/A for others) |
| Maximum depth | Deepest ply reached |
| Execution time | Wall-clock time per decision, via `time.perf_counter()` |
| Decision quality | A shared, depth-independent static score of the position *after* the chosen move, so different algorithms are judged by the same yardstick |

### AI tournament

`run_tournament` plays **complete games** between two different strategies:

- At least **5 games** (up to 20 in the UI) on the selected board size and depth
- **Seats alternate** every game, so neither algorithm benefits from always moving first
- Both sides use the shared evaluation, so results reflect the *search method*, not a difference in knowledge
- Reports wins, losses, draws, win rate, average time per decision, and average decision evaluation
- Any illegal move returned by an algorithm aborts the tournament with a clear error

> Tip: keep depth at 2 for quick results; deeper tournaments can take a while because the UI is single-threaded.

---

## Save File Format

Games are saved as human-readable JSON:

```json
{
  "version": 1,
  "strategy": "Alpha-Beta",
  "depth": 4,
  "difficulty": "Medium",
  "board_size": "7 x 6",
  "move_ordering": true,
  "moves": [
    { "player": 1, "col": 3 },
    { "player": 2, "col": 3 }
  ]
}
```

Only the **move list** is stored; the board is rebuilt by replaying it. On load, the file is rigorously validated before anything is applied: supported version, legal board size and AI settings, strict human/AI alternation, columns within range, no moves into full columns, and no moves after the game has ended. A corrupt or hand-edited file produces an error message instead of crashing, and the previous board size is restored.

## Configuration Reference

| Setting | Options | Notes |
|---|---|---|
| AI strategy | Minimax, Alpha-Beta, A\*, Greedy | Can be changed mid-game |
| Difficulty | Easy / Medium / Hard | Depth 2 / 4 / 5 |
| Board size (columns × rows) | 7 × 6, 6 × 5, 8 × 7, 9 × 7 | Starts a new game |
| Move ordering | On / Off | Centre-first column ordering |

Tunable constants live at the top of `algorithms.py` (`WIN_SCORE`) and inside `evaluate_window` / `evaluate` (window weights, centre bonus, immediate-win bonuses).

## Known Limitations

- **The UI freezes while the AI thinks.** Search runs on Tkinter's main thread, so deep searches (Hard, large boards, or Minimax without pruning) cause a short pause.
- **No transposition table.** Positions reached by different move orders are searched again each time.
- **Greedy is not adversarially optimal** because it does not search opponent replies.
- **Human always moves first** in the GUI. (Tournaments do alternate seats.)
- Win detection rescans the whole board each call, which is simple and correct but not the fastest approach.

## Possible Improvements

- Run the search in a background thread (or process) to keep the UI responsive
- Add a transposition table with Zobrist hashing
- Add iterative deepening with a time limit instead of a fixed depth
- Replace the board tuples with bitboards for much faster win detection
- Add a "human plays second" option and a two-player mode
- Add unit tests for move generation, win detection, and the algorithms (for instance, assert that Alpha-Beta and Minimax return equal evaluations)

## License

Add your license here (for example MIT).
