import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from algorithms import (
    AI,
    COLS,
    HUMAN,
    ROWS,
    LAST_STATS,
    STRATEGIES,
    STRATEGY_HELP,
    drop_piece,
    get_winning_line,
    legal_moves,
    new_board,
    build_test_positions,
    run_comparison,
    run_tournament,
    set_board_size,
    winner,
)
CELL_SIZE = 72
BOARD_COLOR = "#1769aa"
EMPTY_COLOR = "#f4f7fb"
HUMAN_COLOR = "#f14e5a"
AI_COLOR = "#ffd43b"
BACKGROUND_COLOR = "#eef3f8"
PANEL_COLOR = "#ffffff"
TITLE_COLOR = "#16324f"
MUTED_COLOR = "#718096"
BOARD_SHADOW = "#c7d3df"


class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect Four AI Lab")
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        window_width = min(1120, screen_width - 40)
        window_height = min(780, screen_height - 80)
        root.geometry("{}x{}".format(window_width, window_height))
        root.minsize(min(760, window_width), min(520, window_height))
        self.root.resizable(True, True)
        global COLS, ROWS
        COLS, ROWS = 7, 6
        set_board_size(ROWS, COLS)
        self.board = new_board()
        self.moves = []
        self.game_over = False
        self.hover_col = None
        self.ai_job = None
        self.strategy = tk.StringVar(value="Alpha-Beta")
        self.depth = tk.StringVar(value="4")
        self.difficulty = tk.StringVar(value="Medium")
        self.board_size = tk.StringVar(value="7 x 6")
        self.move_ordering = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="Your turn - choose a column.")
        self.strategy_info = tk.StringVar(value=STRATEGY_HELP[self.strategy.get()])
        self.last_move = None
        self.last_evaluation = tk.StringVar(value="Evaluation: -")
        self.visited_nodes = tk.StringVar(value="Visited nodes: -")
        self.pruned_nodes = tk.StringVar(value="Pruned nodes: -")
        self.tt_touched = tk.StringVar(value="TT opened/touched: -")
        self.tt_hits = tk.StringVar(value="TT hits: -")
        self.tt_size = tk.StringVar(value="TT stored entries: -")
        self.max_depth_reached = tk.StringVar(value="Maximum depth: -")
        self.execution_time = tk.StringVar(value="Execution time: -")
        self.selected_algorithm = tk.StringVar(value="Algorithm: -")
        self.selected_column = tk.StringVar(value="Selected column: -")
        self.board_cell_size = CELL_SIZE
        self.board_origin_x = 0
        self.board_origin_y = 0

        self._build_ui()
        self.draw_board()

    def _build_ui(self):
        root = self.root
        root.configure(bg=BACKGROUND_COLOR)
        outer = tk.Frame(root, bg=BACKGROUND_COLOR, padx=16, pady=12)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=BACKGROUND_COLOR)
        header.pack(fill="x", pady=(0, 10))
        title_row = tk.Frame(header, bg=BACKGROUND_COLOR)
        title_row.pack(anchor="w")
        tk.Canvas(title_row, width=42, height=42, bg=BACKGROUND_COLOR, highlightthickness=0).pack(
            side="left", padx=(0, 10)
        )
        title_row.children[list(title_row.children)[0]].create_oval(
            3, 3, 21, 21, fill=HUMAN_COLOR, outline="#d93d49"
        )
        title_row.children[list(title_row.children)[0]].create_oval(
            21, 21, 39, 39, fill=AI_COLOR, outline="#d6ad26"
        )
        tk.Label(
            title_row,
            text="CONNECT FOUR",
            font=("Segoe UI", 24, "bold"),
            fg=TITLE_COLOR,
            bg=BACKGROUND_COLOR,
        ).pack(side="left")
        tk.Label(
            header,
            text="AI LAB  *  Choose a strategy and make your move",
            font=("Segoe UI", 10),
            fg=MUTED_COLOR,
            bg=BACKGROUND_COLOR,
        ).pack(anchor="w", padx=52)

        content = tk.Frame(outer, bg=BACKGROUND_COLOR)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        board_card = tk.Frame(
            content,
            bg=PANEL_COLOR,
            highlightthickness=1,
            highlightbackground="#dce5ef",
            padx=10,
            pady=10,
        )
        board_card.grid(row=0, column=0, sticky="nsew")
        board_card.grid_columnconfigure(0, weight=1)
        board_card.grid_rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            board_card,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg=PANEL_COLOR,
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", self._on_leave)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        panel_host = tk.Frame(
            content, bg=PANEL_COLOR, width=270,
            highlightthickness=1, highlightbackground="#dce5ef",
        )
        panel_host.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        panel_host.grid_propagate(False)
        panel_host.grid_rowconfigure(0, weight=1)
        panel_host.grid_columnconfigure(0, weight=1)
        panel_canvas = tk.Canvas(
            panel_host, bg=PANEL_COLOR, width=250, highlightthickness=0
        )
        panel_scrollbar = ttk.Scrollbar(
            panel_host, orient="vertical", command=panel_canvas.yview
        )
        panel_canvas.configure(yscrollcommand=panel_scrollbar.set)
        panel_canvas.grid(row=0, column=0, sticky="nsew")
        panel_scrollbar.grid(row=0, column=1, sticky="ns")
        panel = tk.Frame(panel_canvas, bg=PANEL_COLOR, padx=14, pady=12)
        panel_window = panel_canvas.create_window(
            (0, 0), window=panel, anchor="nw"
        )
        panel.bind(
            "<Configure>",
            lambda _event: panel_canvas.configure(
                scrollregion=panel_canvas.bbox("all")
            ),
        )
        panel_canvas.bind(
            "<Configure>",
            lambda event: panel_canvas.itemconfigure(
                panel_window, width=event.width
            ),
        )

        turn_card = tk.Frame(panel, bg="#edf5ff", padx=10, pady=8)
        turn_card.pack(fill="x", pady=(0, 12))
        tk.Label(
            turn_card,
            text="CURRENT TURN",
            font=("Segoe UI", 8, "bold"),
            fg="#7a8da3",
            bg="#edf5ff",
        ).pack(anchor="w")
        self.status_label = tk.Label(
            turn_card,
            textvariable=self.status,
            bg="#edf5ff",
            fg=TITLE_COLOR,
            font=("Segoe UI", 10, "bold"),
            wraplength=190,
            justify="left",
            height=2,
        )
        self.status_label.pack(anchor="w", pady=(3, 0))

        self._section_label(panel, "AI STRATEGY")
        strategy_box = ttk.Combobox(
            panel,
            textvariable=self.strategy,
            values=list(STRATEGIES),
            state="readonly",
            width=24,
        )
        strategy_box.pack(fill="x", pady=(5, 6))
        strategy_box.bind("<<ComboboxSelected>>", self._on_strategy_change)
        tk.Label(
            panel,
            textvariable=self.strategy_info,
            bg=PANEL_COLOR,
            fg=MUTED_COLOR,
            font=("Segoe UI", 9),
            wraplength=195,
            justify="left",
            height=3,
        ).pack(anchor="w", pady=(0, 14))

        self._section_label(panel, "DIFFICULTY")
        difficulty_box = ttk.Combobox(
            panel,
            textvariable=self.difficulty,
            values=("Easy", "Medium", "Hard"),
            state="readonly",
            width=12,
        )
        difficulty_box.pack(anchor="w", pady=(5, 3))
        difficulty_box.bind("<<ComboboxSelected>>", self._on_difficulty_change)
        tk.Label(
            panel,
            text="Easy = depth 2  *  Medium = depth 4  *  Hard = depth 5",
            bg=PANEL_COLOR,
            fg=MUTED_COLOR,
            font=("Segoe UI", 8),
            wraplength=195,
            justify="left",
        ).pack(anchor="w", pady=(0, 10))

        self._section_label(panel, "BOARD SIZE")
        size_box = ttk.Combobox(
            panel,
            textvariable=self.board_size,
            values=("7 x 6", "6 x 5", "8 x 7", "9 x 7"),
            state="readonly",
            width=12,
        )
        size_box.pack(anchor="w", pady=(5, 8))
        size_box.bind("<<ComboboxSelected>>", self._on_board_size_change)
        ttk.Checkbutton(
            panel,
            text="Move ordering",
            variable=self.move_ordering,
        ).pack(anchor="w", pady=(0, 12))

        self._section_label(panel, "GAME")
        self._button(panel, "New game", self.new_game, primary=True)
        self._button(panel, "Restart", self.restart_game)
        self._button(panel, "Reset board", self.reset_board)
        self._button(panel, "Undo turn", self.undo_turn)
        self._button(panel, "Save game", self.save_game)
        self._button(panel, "Load game", self.load_game)
        self._button(panel, "Replay game", self.open_replay)
        self._button(panel, "Compare algorithms", self.open_comparison)

        self._section_label(panel, "AI SEARCH INFO")
        stats_card = tk.Frame(panel, bg="#f5f8fc", padx=8, pady=7)
        stats_card.pack(fill="x", pady=(5, 0))
        for variable in (
            self.selected_algorithm,
            self.selected_column,
            self.last_evaluation,
            self.visited_nodes,
            self.pruned_nodes,
            self.tt_touched,
            self.tt_hits,
            self.tt_size,
            self.max_depth_reached,
            self.execution_time,
        ):
            tk.Label(
                stats_card,
                textvariable=variable,
                bg="#f5f8fc",
                fg=TITLE_COLOR,
                font=("Segoe UI", 8),
                anchor="w",
            ).pack(fill="x", pady=1)

        tk.Label(
            panel,
            text="You play red. The AI plays yellow.\nClick a column to drop a disc.",
            bg=PANEL_COLOR,
            fg=MUTED_COLOR,
            font=("Segoe UI", 9),
            justify="left",
            wraplength=195,
        ).pack(anchor="w", pady=(12, 0))

    @staticmethod
    def _section_label(parent, text):
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 8, "bold"),
            fg=MUTED_COLOR,
            bg=PANEL_COLOR,
        ).pack(anchor="w")

    @staticmethod
    def _button(parent, text, command, primary=False):
        style = "Accent.TButton" if primary else "TButton"
        ttk.Button(parent, text=text, command=command, style=style).pack(
            fill="x", pady=3
        )

    def draw_board(self, canvas=None, board=None, preview=False):
        canvas = canvas or self.canvas
        board = self.board if board is None else board
        canvas.delete("all")
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        if canvas_width <= 1:
            canvas_width = canvas.winfo_reqwidth()
        if canvas_height <= 1:
            canvas_height = canvas.winfo_reqheight()
        cell_size = min(canvas_width / COLS, canvas_height / ROWS)
        width = COLS * cell_size
        height = ROWS * cell_size
        origin_x = (canvas_width - width) / 2
        origin_y = (canvas_height - height) / 2
        if canvas is self.canvas:
            self.board_cell_size = cell_size
            self.board_origin_x = origin_x
            self.board_origin_y = origin_y
        winning_line = get_winning_line(board)
        canvas.create_rectangle(
            origin_x + 4, origin_y + 5,
            origin_x + width + 4, origin_y + height + 5,
            fill=BOARD_SHADOW, outline=""
        )
        canvas.create_rectangle(
            origin_x, origin_y, origin_x + width, origin_y + height,
            fill=BOARD_COLOR, outline="#0e578f", width=2
        )
        preview_col = None
        if preview:
            preview_col = self.hover_col
        for row in range(ROWS):
            for col in range(COLS):
                x = origin_x + (col + 0.5) * cell_size
                y = origin_y + (row + 0.5) * cell_size
                piece = board[row][col]
                color = HUMAN_COLOR if piece == HUMAN else AI_COLOR if piece == AI else EMPTY_COLOR
                if preview and preview_col == col and not piece:
                    for below_row in range(ROWS - 1, -1, -1):
                        if board[below_row][col] == 0:
                            if row == below_row:
                                color = "#ffc2c6"
                            break
                radius = cell_size * 0.39
                canvas.create_oval(
                    x - radius + 2, y - radius + 3,
                    x + radius + 2, y + radius + 3,
                    fill="#12567e", outline="", stipple="gray50"
                )
                canvas.create_oval(
                    x - radius, y - radius, x + radius, y + radius,
                    fill=color, outline="#ffffff" if piece else "#e8edf3", width=1
                )
                if piece:
                    canvas.create_oval(
                        x - radius * 0.62, y - radius * 0.66,
                        x - radius * 0.22, y - radius * 0.26,
                        fill="#ffffff", outline="", stipple="gray25"
                    )
                if winning_line and (row, col) in winning_line:
                    canvas.create_oval(
                        x - radius * 0.7, y - radius * 0.7,
                        x + radius * 0.7, y + radius * 0.7,
                        fill="", outline="#111827",
                        width=max(2, int(cell_size * 0.06)),
                    )

    def _on_canvas_resize(self, _event=None):
        self.draw_board(preview=self.hover_col is not None)

    def _on_click(self, event):
        if self.game_over or self.ai_job is not None or len(self.moves) % 2:
            return
        if self.board_cell_size <= 0:
            return
        if not (
            self.board_origin_y <= event.y <
            self.board_origin_y + ROWS * self.board_cell_size
        ):
            return
        col = int((event.x - self.board_origin_x) // self.board_cell_size)
        if col < 0 or col >= COLS or self.board[0][col] != 0:
            return
        self._play(col, HUMAN)
        if not self.game_over:
            self._schedule_ai_turn()

    def _on_motion(self, event):
        if self.board_cell_size <= 0:
            return
        col = int((event.x - self.board_origin_x) // self.board_cell_size)
        if event.y < self.board_origin_y or event.y >= self.board_origin_y + ROWS * self.board_cell_size:
            col = -1
        self.hover_col = col if 0 <= col < COLS else None
        if not self.game_over:
            self.draw_board(preview=True)

    def _on_leave(self, _event):
        self.hover_col = None
        self.draw_board()

    def _play_ai(self):
        self.ai_job = None
        if self.game_over or not self.moves or len(self.moves) % 2 == 0:
            return
        strategy = self.strategy.get()
        col, evaluation = STRATEGIES[strategy](
            self.board,
            int(self.depth.get()),
            self.move_ordering.get(),
        )
        self.last_move = col
        self.selected_algorithm.set("Algorithm: {}".format(strategy))
        self.selected_column.set(
            "Selected column: {}".format("-" if col is None else col + 1)
        )
        self.last_evaluation.set(
            "Evaluation: {}".format(evaluation)
        )
        self.visited_nodes.set("Visited nodes: {}".format(LAST_STATS["visited"]))
        pruned = LAST_STATS["pruned"] if LAST_STATS["supports_pruning"] else "N/A"
        self.pruned_nodes.set("Pruned nodes: {}".format(pruned))
        self.tt_touched.set("TT opened/touched: {}".format(LAST_STATS["tt_touched"]))
        self.tt_hits.set("TT hits: {}".format(LAST_STATS["tt_hits"]))
        self.tt_size.set("TT stored entries: {}".format(LAST_STATS["tt_size"]))
        self.max_depth_reached.set(
            "Maximum depth: {}".format(LAST_STATS["max_depth"])
        )
        self.execution_time.set(
            "Execution time: {:.2f} ms".format(LAST_STATS["elapsed_ms"])
        )
        if col is None:
            return
        if col not in legal_moves(self.board):
            messagebox.showerror(
                "AI move error",
                "{} selected a full or invalid column.".format(strategy),
                parent=self.root,
            )
            self.status.set("AI move failed. Start a new game or choose another strategy.")
            return
        self._play(col, AI)

    def _schedule_ai_turn(self):
        if self.ai_job is None and not self.game_over:
            self.status.set("AI is thinking...")
            self.ai_job = self.root.after(80, self._play_ai)

    def _cancel_ai_turn(self):
        if self.ai_job is not None:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None

    def _play(self, col, player):
        if self.game_over or col not in legal_moves(self.board):
            return
        updated = drop_piece(self.board, col, player)
        if updated is None:
            return
        self.board = updated
        self.moves.append({"player": player, "col": col})
        self.draw_board()
        result = winner(self.board)
        if result == HUMAN:
            self.game_over = True
            self.status.set("You win! Great game.")
        elif result == AI:
            self.game_over = True
            self.status.set("The AI wins. Try another strategy!")
        elif not legal_moves(self.board):
            self.game_over = True
            self.status.set("It's a draw.")
        elif player == HUMAN:
            self.status.set("AI is thinking...")
        else:
            self.status.set("Your turn - choose a column.")

    def new_game(self):
        self._cancel_ai_turn()
        self.board = new_board()
        self.moves = []
        self.game_over = False
        self.hover_col = None
        self.last_move = None
        self.selected_algorithm.set("Algorithm: -")
        self.selected_column.set("Selected column: -")
        self.last_evaluation.set("Evaluation: -")
        self.visited_nodes.set("Visited nodes: -")
        self.pruned_nodes.set("Pruned nodes: -")
        self.tt_touched.set("TT opened/touched: -")
        self.tt_hits.set("TT hits: -")
        self.tt_size.set("TT stored entries: -")
        self.max_depth_reached.set("Maximum depth: -")
        self.execution_time.set("Execution time: -")
        self.status.set("Your turn - choose a column.")
        self.draw_board()

    def restart_game(self):
        self.new_game()

    def reset_board(self):
        self.new_game()

    def undo_turn(self):
        if not self.moves:
            return
        self._cancel_ai_turn()
        remove_count = 1
        if self.moves[-1]["player"] == AI and len(self.moves) > 1:
            remove_count = 2
        self.moves = self.moves[:-remove_count]
        self._restore_moves(self.moves)
        self.game_over = False
        self.status.set("Your turn - choose a column.")
        self.draw_board()

    def _restore_moves(self, moves):
        self.board = new_board()
        for move in moves:
            updated = drop_piece(self.board, move["col"], move["player"])
            if updated is None:
                raise ValueError("The saved game contains an invalid move.")
            self.board = updated

    def save_game(self):
        path = filedialog.asksaveasfilename(
            title="Save Connect Four game",
            defaultextension=".json",
            filetypes=(("Connect Four save", "*.json"), ("All files", "*.*")),
        )
        if not path:
            return
        data = {
            "version": 1,
            "strategy": self.strategy.get(),
            "depth": int(self.depth.get()),
            "difficulty": self.difficulty.get(),
            "board_size": self.board_size.get(),
            "move_ordering": self.move_ordering.get(),
            "moves": self.moves,
        }
        try:
            with open(path, "w", encoding="utf-8") as save_file:
                json.dump(data, save_file, indent=2)
        except OSError as error:
            messagebox.showerror("Could not save game", str(error), parent=self.root)
            return
        self.status.set("Game saved.")

    def load_game(self):
        global COLS, ROWS
        path = filedialog.askopenfilename(
            title="Load Connect Four game",
            filetypes=(("Connect Four save", "*.json"), ("All files", "*.*")),
        )
        if not path:
            return
        previous_dimensions = (ROWS, COLS)
        try:
            with open(path, "r", encoding="utf-8") as save_file:
                data = json.load(save_file)
            if not isinstance(data, dict) or data.get("version") != 1:
                raise ValueError("This is not a supported Connect Four save.")
            moves = data.get("moves")
            if not isinstance(moves, list):
                raise ValueError("The save file has no valid move history.")
            board_size = data.get("board_size", "7 x 6")
            if board_size not in ("7 x 6", "6 x 5", "8 x 7", "9 x 7"):
                raise ValueError("The save file has an invalid board size.")
            size_parts = board_size.replace("x", " ").split()
            cols, rows = int(size_parts[0]), int(size_parts[1])
            set_board_size(rows, cols)
            board = new_board()
            for index, move in enumerate(moves):
                expected_player = HUMAN if index % 2 == 0 else AI
                if (
                    not isinstance(move, dict)
                    or move.get("player") != expected_player
                    or not isinstance(move.get("col"), int)
                    or not 0 <= move["col"] < COLS
                ):
                    raise ValueError("The save file contains an invalid move.")
                board = drop_piece(board, move["col"], expected_player)
                if board is None:
                    raise ValueError("The save file contains a move in a full column.")
                if winner(board) and index != len(moves) - 1:
                    raise ValueError("The save file has moves after the game ended.")
            strategy = data.get("strategy", self.strategy.get())
            depth = str(data.get("depth", self.depth.get()))
            difficulty = data.get("difficulty", "Medium")
            if (
                not isinstance(strategy, str)
                or strategy not in STRATEGIES
                or depth not in ("2", "3", "4", "5")
            ):
                raise ValueError("The save file has an invalid AI setting.")
            if difficulty not in ("Easy", "Medium", "Hard"):
                raise ValueError("The save file has an invalid difficulty.")
            if not isinstance(data.get("move_ordering", True), bool):
                raise ValueError("The save file has an invalid move-ordering setting.")
        except (OSError, json.JSONDecodeError, ValueError) as error:
            set_board_size(*previous_dimensions)
            messagebox.showerror("Could not load game", str(error), parent=self.root)
            return

        self._cancel_ai_turn()
        COLS, ROWS = cols, rows
        self.canvas.configure(
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
        )
        self.moves = moves
        self.board = board
        self.strategy.set(strategy)
        self.depth.set(depth)
        self.difficulty.set(difficulty)
        self.board_size.set(board_size)
        self.move_ordering.set(bool(data.get("move_ordering", True)))
        self.strategy_info.set(STRATEGY_HELP[strategy])
        self.game_over = bool(winner(board) or not legal_moves(board))
        if winner(board) == HUMAN:
            self.status.set("Loaded game - you won.")
        elif winner(board) == AI:
            self.status.set("Loaded game - the AI won.")
        elif self.game_over:
            self.status.set("Loaded game - it's a draw.")
        elif len(moves) % 2:
            self._schedule_ai_turn()
        else:
            self.status.set("Loaded game - your turn.")
        self.draw_board()

    def _on_strategy_change(self, _event=None):
        self.strategy_info.set(STRATEGY_HELP[self.strategy.get()])

    def _on_difficulty_change(self, _event=None):
        depths = {"Easy": "2", "Medium": "4", "Hard": "5"}
        self.depth.set(depths[self.difficulty.get()])

    def _on_board_size_change(self, _event=None):
        selected = self.board_size.get()
        parts = selected.replace("x", " ").split()
        if len(parts) != 2:
            return
        cols, rows = int(parts[0]), int(parts[1])
        global COLS, ROWS
        set_board_size(rows, cols)
        COLS, ROWS = cols, rows
        self.canvas.configure(
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
        )
        self.new_game()

    def open_comparison(self):
        window = tk.Toplevel(self.root)
        window.title("Algorithm Comparison and AI Tournament")
        width = min(1120, self.root.winfo_screenwidth() - 50)
        height = min(760, self.root.winfo_screenheight() - 90)
        window.geometry("{}x{}".format(width, height))
        window.minsize(min(760, width), min(540, height))
        window.configure(bg="#f3f6fb")

        notebook = ttk.Notebook(window)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        compare_tab = tk.Frame(notebook, bg="#f3f6fb")
        tournament_tab = tk.Frame(notebook, bg="#f3f6fb")
        notebook.add(compare_tab, text="Algorithm comparison")
        notebook.add(tournament_tab, text="AI tournament")
        names = ("Minimax", "Alpha-Beta", "A*", "Greedy")

        tk.Label(
            compare_tab,
            text="Same three repeatable legal positions, board size, depth, and move ordering.",
            bg="#f3f6fb", fg=MUTED_COLOR, font=("Segoe UI", 9),
        ).pack(anchor="w", padx=8, pady=(8, 3))
        compare_table = ttk.Treeview(
            compare_tab, columns=("Metric",) + names,
            show="headings", height=9,
        )
        compare_table.heading("Metric", text="Metric")
        compare_table.column("Metric", width=220, anchor="w")
        for name in names:
            compare_table.heading(name, text=name)
            compare_table.column(name, width=145, anchor="center")
        compare_table.pack(fill="x", padx=8, pady=4)

        chart_frame = tk.Frame(compare_tab, bg="#f3f6fb")
        chart_frame.pack(fill="both", expand=True, padx=4)
        charts = {}
        for index, key in enumerate(
            ("elapsed_ms", "visited", "tt_touched", "evaluation")
        ):
            chart = tk.Canvas(
                chart_frame, height=130, bg="white",
                highlightthickness=1, highlightbackground="#dce5ef",
            )
            chart.grid(
                row=index // 2, column=index % 2, sticky="nsew",
                padx=4, pady=4,
            )
            charts[key] = chart
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_columnconfigure(1, weight=1)
        chart_frame.grid_rowconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(1, weight=1)
        compare_note = tk.StringVar(value="")
        comparison_depth = tk.StringVar(value="2")
        tk.Label(
            compare_tab, textvariable=compare_note, bg="#f3f6fb",
            fg=MUTED_COLOR, font=("Segoe UI", 8), wraplength=1050,
            justify="left",
        ).pack(anchor="w", padx=8, pady=3)

        def draw_bars(canvas, data, key, title, no_data=False):
            canvas.delete("all")
            canvas.update_idletasks()
            width = max(canvas.winfo_width(), 320)
            height = max(canvas.winfo_height(), 115)
            canvas.create_text(
                width / 2, 12, text=title,
                fill=TITLE_COLOR, font=("Segoe UI", 9, "bold"),
            )
            values = [item[key] for item in data if item[key] is not None]
            if no_data or not values:
                canvas.create_text(
                    width / 2, height / 2, text="N/A",
                    fill=MUTED_COLOR, font=("Segoe UI", 9),
                )
                return
            minimum = min(0, min(values))
            maximum = max(0, max(values))
            span = max(maximum - minimum, 1)
            baseline = 28 + (height - 45) * maximum / span
            canvas.create_line(16, baseline, width - 10, baseline, fill="#aab7c4")
            slot = (width - 30) / max(len(data), 1)
            for index, item in enumerate(data):
                value = item[key]
                x = 16 + slot * (index + 0.5)
                if value is None:
                    canvas.create_text(
                        x, height - 10, text="N/A",
                        fill=MUTED_COLOR, font=("Segoe UI", 7),
                    )
                    continue
                end_y = 28 + (height - 45) * (maximum - value) / span
                canvas.create_rectangle(
                    x - min(22, slot * 0.3), baseline,
                    x + min(22, slot * 0.3), end_y,
                    fill=("#1769aa", "#2a9d8f", "#e9a23b", "#8e63b6")[index],
                    outline="",
                )
                canvas.create_text(
                    x, max(24, end_y - 7), text="{:.1f}".format(value),
                    fill=TITLE_COLOR, font=("Segoe UI", 7),
                )
                canvas.create_text(
                    x, height - 10, text=item["algorithm"],
                    fill=MUTED_COLOR, font=("Segoe UI", 7),
                )

        def run_algorithm_comparison():
            try:
                positions = build_test_positions(ROWS, COLS)
                samples = {name: [] for name in names}
                for position in positions:
                    for row in run_comparison(
                        position, int(comparison_depth.get()),
                        self.move_ordering.get(),
                    ):
                        samples[row["algorithm"]].append(row)
            except (ValueError, KeyError) as error:
                messagebox.showerror("Comparison failed", str(error), parent=window)
                return

            results = []
            compare_table.delete(*compare_table.get_children())
            for name in names:
                items = samples[name]
                result = {"algorithm": name}
                for key in (
                    "evaluation", "visited", "tt_touched", "tt_hits", "tt_size",
                    "max_depth", "elapsed_ms", "decision_quality",
                ):
                    result[key] = sum(item[key] for item in items) / len(items)
                result["pruned"] = (
                    sum(item["pruned"] for item in items) / len(items)
                    if name == "Alpha-Beta" else None
                )
                result["move"] = " / ".join(
                    "-" if item["move"] is None else str(item["move"])
                    for item in items
                )
                results.append(result)

            metrics = (
                ("Selected move (positions 1 / 2 / 3)", "move"),
                ("Evaluation score (mean)", "evaluation"),
                ("Visited nodes (mean)", "visited"),
                ("Pruned nodes (mean)", "pruned"),
                ("TT opened/touched (mean)", "tt_touched"),
                ("TT hits (mean)", "tt_hits"),
                ("TT stored entries (mean)", "tt_size"),
                ("Maximum depth (mean)", "max_depth"),
                ("Execution time ms (mean)", "elapsed_ms"),
                ("Decision quality: immediate common-eval mean", "decision_quality"),
            )
            for label, key in metrics:
                values = []
                for result in results:
                    value = result[key]
                    if key == "move":
                        values.append(value)
                    elif value is None:
                        values.append("N/A")
                    elif key == "elapsed_ms":
                        values.append("{:.2f}".format(value))
                    else:
                        values.append("{:.1f}".format(value))
                compare_table.insert("", "end", values=(label,) + tuple(values))

            draw_bars(charts["elapsed_ms"], results, "elapsed_ms", "Execution time (ms)")
            draw_bars(charts["visited"], results, "visited", "Visited nodes")
            draw_bars(charts["tt_touched"], results, "tt_touched", "TT opened/touched")
            draw_bars(charts["evaluation"], results, "evaluation", "Evaluation score")
            compare_note.set(
                "Zobrist hashing keys board states for the transposition table. "
                "TT opened/touched counts lookups, TT hits counts cached cutoffs, "
                "and TT stored entries shows how many entries were saved."
            )

        compare_controls = tk.Frame(compare_tab, bg="#f3f6fb")
        compare_controls.pack(fill="x", padx=8, pady=(0, 6))
        tk.Label(
            compare_controls,
            text="Board {} x {} | move ordering {}".format(
                COLS, ROWS, "on" if self.move_ordering.get() else "off",
            ),
            bg="#f3f6fb", fg=TITLE_COLOR, font=("Segoe UI", 9),
        ).pack(side="left")
        tk.Label(
            compare_controls, text="Search depth",
            bg="#f3f6fb", fg=TITLE_COLOR, font=("Segoe UI", 9),
        ).pack(side="left", padx=(14, 4))
        ttk.Combobox(
            compare_controls, textvariable=comparison_depth,
            values=("2", "3", "4", "5"), state="readonly", width=4,
        ).pack(side="left")
        tk.Label(
            compare_controls, text="(2 is quickest; deeper searches take longer)",
            bg="#f3f6fb", fg=MUTED_COLOR, font=("Segoe UI", 8),
        ).pack(side="left", padx=5)
        ttk.Button(
            compare_controls, text="Run comparison",
            command=run_algorithm_comparison,
        ).pack(side="right")

        tk.Label(
            tournament_tab,
            text="Real games from the same empty board; the first configuration alternates seats.",
            bg="#f3f6fb", fg=MUTED_COLOR, font=("Segoe UI", 9),
        ).pack(anchor="w", padx=8, pady=(8, 3))
        controls = tk.Frame(tournament_tab, bg="#f3f6fb")
        controls.pack(fill="x", padx=8, pady=4)
        first = tk.StringVar(value="Minimax")
        second = tk.StringVar(value="Alpha-Beta")
        game_count = tk.StringVar(value="5")
        tournament_depth = tk.StringVar(value="2")
        ttk.Label(controls, text="Configuration A").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            controls, textvariable=first, values=names,
            state="readonly", width=12,
        ).pack(side="left", padx=(0, 8))
        ttk.Label(controls, text="Configuration B").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            controls, textvariable=second, values=names,
            state="readonly", width=12,
        ).pack(side="left", padx=(0, 8))
        ttk.Label(controls, text="Games (minimum 5)").pack(side="left", padx=(0, 4))
        ttk.Spinbox(
            controls, textvariable=game_count, from_=5, to=20, width=5,
        ).pack(side="left", padx=(0, 8))
        ttk.Label(controls, text="Depth").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            controls, textvariable=tournament_depth,
            values=("2", "3", "4", "5"), state="readonly", width=4,
        ).pack(side="left", padx=(0, 8))
        ttk.Label(
            controls, text="Board {} x {}".format(COLS, ROWS)
        ).pack(side="left", padx=(0, 8))

        game_table_frame = tk.Frame(tournament_tab, bg="#f3f6fb")
        game_table_frame.pack(fill="x", padx=8, pady=4)
        game_table_frame.grid_columnconfigure(0, weight=1)
        game_table = ttk.Treeview(
            game_table_frame, columns=("Game", "First", "Winner", "Moves"),
            show="headings", height=6,
        )
        for column, width in (("Game", 60), ("First", 180), ("Winner", 180), ("Moves", 75)):
            game_table.heading(column, text=column)
            game_table.column(column, width=width, anchor="center")
        game_table.grid(row=0, column=0, sticky="nsew")
        game_scrollbar = ttk.Scrollbar(
            game_table_frame, orient="vertical", command=game_table.yview
        )
        game_scrollbar.grid(row=0, column=1, sticky="ns")
        game_table.configure(yscrollcommand=game_scrollbar.set)

        summary_table = ttk.Treeview(
            tournament_tab,
            columns=("Configuration", "Wins", "Losses", "Draws", "Win rate",
                     "Avg time ms", "Avg decision eval"),
            show="headings", height=2,
        )
        for column, width in (
            ("Configuration", 140), ("Wins", 55), ("Losses", 60), ("Draws", 55),
            ("Win rate", 80), ("Avg time ms", 100), ("Avg decision eval", 135),
        ):
            summary_table.heading(column, text=column)
            summary_table.column(column, width=width, anchor="center")
        summary_table.pack(fill="x", padx=8, pady=4)
        tournament_chart = tk.Canvas(
            tournament_tab, height=150, bg="white",
            highlightthickness=1, highlightbackground="#dce5ef",
        )
        tournament_chart.pack(fill="both", expand=True, padx=8, pady=4)
        tournament_note = tk.StringVar(
            value="Depth 2 is selected by default; deeper five-game tournaments take longer."
        )
        tk.Label(
            tournament_tab, textvariable=tournament_note,
            bg="#f3f6fb", fg=MUTED_COLOR, font=("Segoe UI", 8),
        ).pack(anchor="w", padx=8, pady=(0, 4))

        def run_ai_tournament():
            tournament_note.set("Tournament running; please wait.")
            window.update_idletasks()
            try:
                if first.get() == second.get():
                    raise ValueError("Choose two different AI configurations.")
                result = run_tournament(
                    first.get(), second.get(), int(tournament_depth.get()), ROWS, COLS,
                    games=int(game_count.get()),
                    move_ordering=self.move_ordering.get(),
                )
            except (ValueError, RuntimeError) as error:
                tournament_note.set("Tournament failed.")
                messagebox.showerror("Tournament failed", str(error), parent=window)
                return
            game_table.delete(*game_table.get_children())
            summary_table.delete(*summary_table.get_children())
            for item in result["games"]:
                game_table.insert(
                    "", "end",
                    values=(item["game"], item["first"], item["winner"], item["moves"]),
                )

            configs = (first.get(), second.get())
            for name in configs:
                stats = result["summary"][name]
                summary_table.insert(
                    "", "end",
                    values=(
                        name, stats["wins"], stats["losses"], stats["draws"],
                        "{:.1f}%".format(stats["win_rate"]),
                        "{:.2f}".format(stats["average_time_ms"]),
                        "{:.1f}".format(stats["average_quality"]),
                    ),
                )

            tournament_chart.delete("all")
            chart_width = max(tournament_chart.winfo_width(), 600)
            groups = (
                ("Wins", [result["summary"][name]["wins"] for name in configs] +
                 [result["draws"]]),
                ("Win rate %", [
                    result["summary"][name]["win_rate"] for name in configs
                ]),
                ("Avg time ms", [
                    result["summary"][name]["average_time_ms"] for name in configs
                ]),
                ("Avg decision eval", [
                    result["summary"][name]["average_quality"] for name in configs
                ]),
            )
            group_width = chart_width / len(groups)
            for group_index, (title, values) in enumerate(groups):
                start_x = group_index * group_width
                maximum = max([abs(value) for value in values] + [1])
                tournament_chart.create_text(
                    start_x + group_width / 2, 12, text=title,
                    fill=TITLE_COLOR, font=("Segoe UI", 8, "bold"),
                )
                for index, value in enumerate(values):
                    x = start_x + group_width * (index + 1) / (len(values) + 1)
                    bar_height = 85 * abs(value) / maximum
                    tournament_chart.create_rectangle(
                        x - 15, 112 - bar_height, x + 15, 112,
                        fill=("#1769aa", "#2a9d8f", "#e9a23b")[index],
                        outline="",
                    )
                    label = "Draw" if title == "Wins" and index == 2 else configs[index]
                    tournament_chart.create_text(
                        x, 130, text=label, fill=MUTED_COLOR,
                        font=("Segoe UI", 7),
                    )
                    tournament_chart.create_text(
                        x, max(24, 108 - bar_height),
                        text="{:.1f}".format(value),
                        fill=TITLE_COLOR, font=("Segoe UI", 7),
                    )
            tournament_note.set(
                "Average decision evaluation is the shared static score after each "
                "configuration's moves; execution times are measured per decision."
            )

        ttk.Button(
            controls, text="Run tournament", command=run_ai_tournament,
        ).pack(side="right")
        run_algorithm_comparison()

    def open_replay(self):
        replay = tk.Toplevel(self.root)
        replay.title("Replay Connect Four")
        replay.resizable(False, False)
        replay.configure(bg="#f3f6fb")
        replay_moves = list(self.moves)
        replay_canvas = tk.Canvas(
            replay, width=COLS * CELL_SIZE, height=ROWS * CELL_SIZE,
            bg="#f3f6fb", highlightthickness=0
        )
        replay_canvas.pack(padx=14, pady=(14, 6))
        counter = tk.StringVar()
        tk.Label(
            replay, textvariable=counter, bg="#f3f6fb", fg="#17324d",
            font=("Segoe UI", 10, "bold")
        ).pack(pady=4)
        controls = tk.Frame(replay, bg="#f3f6fb")
        controls.pack(pady=(0, 14))
        index = [0]
        timer = [None]

        def show_position():
            state = new_board()
            for move in replay_moves[:index[0]]:
                state = drop_piece(state, move["col"], move["player"])
            self.draw_board(replay_canvas, state)
            counter.set("Move {} / {}".format(index[0], len(replay_moves)))

        def step(amount):
            index[0] = max(0, min(len(replay_moves), index[0] + amount))
            show_position()

        def toggle_play():
            if timer[0] is not None:
                replay.after_cancel(timer[0])
                timer[0] = None
                play_button.configure(text="Play")
                return
            if index[0] >= len(replay_moves):
                index[0] = 0

            def advance():
                if index[0] >= len(replay_moves):
                    timer[0] = None
                    play_button.configure(text="Play")
                    return
                step(1)
                timer[0] = replay.after(650, advance)

            play_button.configure(text="Pause")
            advance()

        ttk.Button(controls, text="Previous", command=lambda: step(-1)).pack(
            side="left", padx=3
        )
        play_button = ttk.Button(controls, text="Play", command=toggle_play)
        play_button.pack(side="left", padx=3)
        ttk.Button(controls, text="Next", command=lambda: step(1)).pack(
            side="left", padx=3
        )
        ttk.Button(controls, text="Close", command=replay.destroy).pack(
            side="left", padx=3
        )
        replay.protocol(
            "WM_DELETE_WINDOW",
            lambda: (
                replay.after_cancel(timer[0]) if timer[0] is not None else None,
                replay.destroy(),
            ),
        )
        show_position()


def main():
    root = tk.Tk()
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    style.configure(
        "TButton",
        font=("Segoe UI", 9),
        padding=(8, 6),
    )
    style.configure(
        "Accent.TButton",
        foreground="white",
        background="#1769aa",
        font=("Segoe UI", 9, "bold"),
        padding=(8, 7),
    )
    style.map(
        "Accent.TButton",
        background=[("active", "#0f5288"), ("disabled", "#a9bdcc")],
    )
    ConnectFourApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
