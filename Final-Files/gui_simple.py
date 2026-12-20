import time
import tkinter as tk
from tkinter import ttk
import Beam, ExpectiMax, final_AI_project, minimax
from greedy_agent_code import GreedyAgent

# --- 1. Setup, colors & shared game state ---
# Universal 14-slot board: P0 (Bottom) = pits 0..5, store 6 | P1 (Top) = pits 7..12, store 13
ALGOS = ["Minimax", "Alpha-Beta", "Expectimax", "Beam Search", "Greedy"]
DIFF_DEPTH = {"Easy": 2, "Medium": 4, "Hard": 5}
STONE_COLORS = ["#38bdf8", "#fb7185", "#4ade80", "#facc15", "#c084fc", "#fb923c"]
BG, CARD, BORDER = "#0f172a", "#1e293b", "#334155"
WOOD, RIM, PIT_BG, SHADOW = "#6b3e26", "#8c5636", "#3a1f12", "#070b14"
P0_COL, P1_COL, GOLD, PINK = "#34d399", "#fbbf24", "#fde047", "#f472b6"

PIT_POS = {12 - c: (195 + c * 102, 95) for c in range(6)} | {c: (195 + c * 102, 205) for c in range(6)}
STORES = {13: (35, 55, 125, 245), 6: (775, 55, 865, 245)}

board, turn, ai_moves, move_num, run_id = [4]*6 + [0] + [4]*6 + [0], 0, 0, 0, 0
game_over, animating, paused, turn_start = False, False, False, 0.0
timer_id, active_pit, active_text, hover_pit = None, None, "", None
pause_wait = None  # seconds the Human had already thought when Pause was pressed
saved_cfg = {}

# --- 2. Game rules & step-by-step animation snapshots ---
# Return non-empty pit indices for the given player
def get_legal_moves(b, player):
    return [i for i in (range(6) if player == 0 else range(7, 13)) if b[i] > 0]

# Return True when either player's six pits are empty
def is_game_over(b):
    return sum(b[:6]) == 0 or sum(b[7:13]) == 0

# Apply one move and return animation snapshots plus final game state
def get_move_steps(b, player, pit):
    b, stones = list(b), b[pit]
    b[pit] = 0
    my_store, opp_store = (6, 13) if player == 0 else (13, 6)
    steps = [(b.copy(), pit, f"PICK {stones}")]
    idx = pit
    while stones > 0:
        idx = (idx + 1) % 14
        if idx == opp_store:
            continue
        b[idx] += 1
        stones -= 1
        steps.append((b.copy(), idx, "+1"))
    extra = (idx == my_store)
    cap = 0
    own_side = (0 <= idx <= 5) if player == 0 else (7 <= idx <= 12)
    if not extra and own_side and b[idx] == 1 and b[12 - idx] > 0:
        cap = 1 + b[12 - idx]
        b[my_store] += cap
        b[idx] = b[12 - idx] = 0
        steps.append((b.copy(), my_store, f"CAPTURE +{cap}!"))
    if is_game_over(b):
        b[6], b[13] = b[6] + sum(b[:6]), b[13] + sum(b[7:13])
        b[:6], b[7:13], extra = [0]*6, [0]*6, False
        steps.append((b.copy(), None, "GAME OVER"))
    return steps, b, (player if extra else 1 - player), extra, cap

# --- 3. Unified AI caller (connects all 5 algorithms) ---
# Call the selected AI algorithm and return (move, nodes, elapsed_time, depth)
def run_ai(b, player, algo, eval_name, depth, beam_w):
    use_adv, t0 = (eval_name == "Advanced"), time.perf_counter()
    if algo == "Minimax":
        r = minimax.get_best_move(b, player, depth=depth, use_advanced=use_adv)
        move, nodes = r["best_move"], r["nodes_visited"]
    elif algo == "Alpha-Beta":
        move, _, nodes = final_AI_project.get_best_move(b, depth, use_advanced=use_adv, ai_player=player)
    elif algo == "Expectimax":
        move, _, nodes = ExpectiMax.Expectimax(b, player, player, depth, use_advanced=use_adv)
    elif algo == "Beam Search":
        move, _, nodes = Beam.Beam(b, player, player, depth, beam_w, use_advanced=use_adv)
    else:
        move, _, nodes = GreedyAgent(use_advanced=use_adv).choose_move(b, player)
    return move, nodes, time.perf_counter() - t0, (1 if algo == "Greedy" else depth)

# Return the display name for player 0 or 1 in the current mode
def player_name(p):
    if saved_cfg.get("mode") == "AI vs AI":
        return "AI 1 (Bottom)" if p == 0 else "AI 2 (Top)"
    return "YOU" if p == 0 else "AI"

# Return True when the given player is controlled by an AI
def is_ai_turn(p):
    return saved_cfg.get("mode") == "AI vs AI" or p == 1

# --- 4. Draw the wooden board & glossy marble stones ---
# Draw glossy marble stones in a centered grid inside a pit or store
def draw_stones(cx, cy, count, cols, rows, gap=13):
    for i in range(min(count, cols * rows)):
        r, c = divmod(i, cols)
        x, y = cx + (c - (cols - 1) / 2) * gap, cy + (r - (rows - 1) / 2) * gap
        canvas.create_oval(x-6, y-6, x+6, y+6, fill=STONE_COLORS[i % 6], outline="#111")
        canvas.create_oval(x-4, y-4, x-1, y-1, fill="#fff", outline="")

# Redraw the Mancala board, highlights, stone counts, and scoreboard
def draw_board():
    canvas.delete("all")
    legal = get_legal_moves(board, turn) if not game_over and not animating and not paused else []
    ai_mode = saved_cfg.get("mode") == "AI vs AI"
    canvas.create_rectangle(24, 24, 884, 284, fill=SHADOW, outline="")
    canvas.create_rectangle(18, 18, 878, 278, fill=WOOD, outline=RIM, width=5)
    canvas.create_line(145, 150, 755, 150, fill="#4f2c19", width=2)
    canvas.create_text(450, 35, text="AI 2 SIDE (12 -> 7)" if ai_mode else "AI SIDE (12 -> 7)", fill=P1_COL, font=("Segoe UI", 10, "bold"))
    canvas.create_text(450, 264, text="AI 1 SIDE (0 -> 5)" if ai_mode else "YOUR SIDE (Click 1 -> 6)", fill=P0_COL, font=("Segoe UI", 10, "bold"))
    for idx, (x1, y1, x2, y2) in STORES.items():
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        col = GOLD if active_pit == idx else (P0_COL if idx == 6 else P1_COL)
        canvas.create_rectangle(x1, y1, x2, y2, fill=PIT_BG, outline=col, width=4 if active_pit == idx else 2)
        tag = ("AI 1" if ai_mode else "YOU") if idx == 6 else ("AI 2" if ai_mode else "AI")
        canvas.create_text(cx, 41, text=f"{tag} STORE", fill=col, font=("Segoe UI", 9, "bold"))
        draw_stones(cx, cy, board[idx], 3, 6, gap=19)
        canvas.create_text(cx, 260, text=str(board[idx]), fill=col, font=("Segoe UI", 13, "bold"))
    for pit, (cx, cy) in PIT_POS.items():
        p0 = pit < 6
        if pit == active_pit or (pit == hover_pit and pit in legal and not is_ai_turn(turn)):
            outline, w = GOLD, 4
        elif pit in legal:
            outline, w = (P0_COL if p0 else P1_COL), 3
        else:
            outline, w = "#522e1c", 2
        canvas.create_oval(cx-34, cy-34, cx+34, cy+34, fill=PIT_BG, outline=outline, width=w)
        draw_stones(cx, cy, board[pit], 4, 3, gap=12)
        if p0:
            canvas.create_text(cx, 160, text=str(board[pit]), fill=P0_COL, font=("Segoe UI", 11, "bold"))
            canvas.create_text(cx, 249, text=f"#{pit+1}", fill="#e2e8f0", font=("Segoe UI", 9))
        else:
            canvas.create_text(cx, 51, text=f"[{pit}]", fill="#fde68a", font=("Segoe UI", 9))
            canvas.create_text(cx, 140, text=str(board[pit]), fill=P1_COL, font=("Segoe UI", 11, "bold"))
    if active_text and active_pit is not None:
        bx, by = PIT_POS[active_pit] if active_pit in PIT_POS else ((STORES[active_pit][0]+STORES[active_pit][2])//2, 72)
        canvas.create_text(bx, by-16, text=active_text, fill=GOLD, font=("Segoe UI", 10, "bold"))
    score_lbl.config(text=f"{player_name(1)}: {board[13]}    |    {player_name(0)}: {board[6]}")

# --- 5. Animation, turn loop, controls & compact UI ---
# Cancel any scheduled animation or AI timer
def cancel_timer():
    global timer_id
    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None

# Display one stone-drop snapshot at a time using root.after
def animate_steps(steps, i, my_run, done_fn):
    global board, active_pit, active_text, animating, timer_id
    if my_run != run_id:
        return
    if i >= len(steps):
        animating, active_pit, active_text = False, None, ""
        draw_board()
        return done_fn()
    board, active_pit, active_text = steps[i]
    draw_board()
    timer_id = root.after(80 if saved_cfg["mode"] == "AI vs AI" else 110, animate_steps, steps, i+1, my_run, done_fn)

def add_log(msg):
    """Print every move to the terminal and append it to the GUI log box."""
    print(msg)
    log_box.insert("end", msg)
    log_box.see("end")

# Animate a legal move, log it, update AI stats, and advance the turn
def make_move(pit, ai_info=None, human_time=0.0):
    global animating
    mover, my_run = turn, run_id
    steps, final_b, next_p, extra, cap = get_move_steps(board, mover, pit)
    animating = True
    def finish():
        global board, turn, game_over, ai_moves, move_num, paused
        if my_run != run_id:
            return
        board, turn = final_b, next_p
        move_num += 1
        side_n = pit + 1 if pit < 6 else pit - 6
        if ai_info is not None:
            algo, ev, used_d, bw, mv, nodes, elapsed = ai_info
            ai_moves += 1
            who, counter = f"{player_name(mover)} ({algo})", nodes
            d_txt = f"Depth {used_d}" + (f" (W={bw})" if algo == "Beam Search" else "")
            ex_txt = ("YES (Extra Turn!)" if extra else "No") + (f" | Captured {cap}" if cap else "")
            ai_line1.config(text=f"{player_name(mover)}: {algo} ({ev})  |  Move: pit {mv} (#{side_n})  |  {d_txt}")
            ai_line2.config(text=f"Nodes: {nodes:,}  |  Time: {elapsed*1000:.2f} ms ({elapsed:.4f} s)  |  Extra Turn: {ex_txt}  |  AI Moves: {ai_moves}")
        else:
            who, elapsed, counter = player_name(mover), human_time, 0
        notes = (" [EXTRA TURN]" if extra else "") + (f" [CAPTURE +{cap}]" if cap else "")
        add_log(f"#{move_num} | {who} | Move: pit {pit} (#{side_n}) | Time: {elapsed*1000:.2f} ms ({elapsed:.4f} s) | Counter: {counter}{notes}")
        if is_game_over(board):
            game_over = True
            paused = False  # a finished game cannot stay paused
            pause_btn.config(text="Pause")
            p0, p1 = board[6], board[13]
            msg = f"{player_name(0)} WINS! ({p0} to {p1})" if p0 > p1 else f"{player_name(1)} WINS! ({p1} to {p0})" if p1 > p0 else f"DRAW! ({p0} to {p1})"
            status_lbl.config(text=f"GAME OVER — {msg}", fg=P0_COL if p0 > p1 else P1_COL if p1 > p0 else GOLD)
            return draw_board()
        if extra:
            status_lbl.config(text=f"EXTRA TURN! {player_name(next_p)} plays again!" + (f" (Captured {cap})" if cap else ""), fg=GOLD)
        elif cap:
            status_lbl.config(text=f"{player_name(mover)} captured {cap} stones! Next: {player_name(next_p)}", fg=PINK)
        else:
            status_lbl.config(text=f"{player_name(next_p)}'s turn", fg=P0_COL if next_p == 0 else P1_COL)
        next_turn(keep_text=(extra or cap > 0))
    animate_steps(steps, 0, my_run, finish)

# Compute and execute the active AI player's move
def do_ai_turn(my_run):
    global timer_id
    timer_id = None
    if my_run != run_id or game_over or paused or animating:
        return
    c = saved_cfg["bot"] if turn == 0 else saved_cfg["top"]
    mv, nodes, elapsed, used_d = run_ai(board, turn, c["algo"], c["eval"], c["depth"], c["beam"])
    if mv is not None:
        make_move(mv, (c["algo"], c["eval"], used_d, c["beam"], mv, nodes, elapsed))

# Schedule the next AI turn or wait for a Human click
def next_turn(keep_text=False):
    global timer_id, turn_start
    if game_over or animating:
        return
    if paused:
        status_lbl.config(text="PAUSED — Click Resume", fg=GOLD)
        return draw_board()
    if is_ai_turn(turn):
        if not keep_text:
            status_lbl.config(text=f"{player_name(turn)} is thinking...", fg=P0_COL if turn == 0 else P1_COL)
        draw_board()
        root.update_idletasks()
        cancel_timer()
        timer_id = root.after(220, do_ai_turn, run_id)
    else:
        turn_start = time.perf_counter()
        if not keep_text:
            status_lbl.config(text="YOUR TURN — Click a highlighted pit (1-6)!", fg=P0_COL)
        draw_board()

# Return the Human pit index (0..5) under cursor coordinates, or None
def pit_at(x, y):
    return next((p for p in range(6) if (x-PIT_POS[p][0])**2 + (y-PIT_POS[p][1])**2 <= 36**2), None)

# Handle a mouse click on a legal Human pit
def on_click(e):
    p = pit_at(e.x, e.y)
    if not game_over and not animating and not paused and not is_ai_turn(turn) and p in get_legal_moves(board, turn):
        make_move(p, human_time=(time.perf_counter() - turn_start if turn_start else 0.0))

# Highlight a legal Human pit under the mouse cursor
def on_hover(e):
    global hover_pit
    p = None if (game_over or animating or paused or is_ai_turn(turn)) else pit_at(e.x, e.y)
    p = p if p in get_legal_moves(board, turn) else None
    if p != hover_pit:
        hover_pit = p
        canvas.config(cursor="hand2" if p is not None else "")
        draw_board()

# Read and clamp an integer from a Tk StringVar
def read_int(var, default, low, high):
    try:
        v = max(low, min(high, int(var.get())))
    except (ValueError, tk.TclError):
        v = default
    var.set(str(v))
    return v

# Read one AI row's settings into a plain dictionary
def read_ai_cfg(u):
    return {"algo": u["algo"].get(), "eval": u["eval"].get(), "depth": read_int(u["depth"], 4, 1, 7), "beam": read_int(u["beam"], 5, 1, 20)}

# Start a new game from UI settings, or restart with saved settings
def start_game(restart=False):
    global board, turn, game_over, animating, paused, run_id, active_pit, active_text, hover_pit, ai_moves, move_num, turn_start, saved_cfg
    cancel_timer()
    run_id += 1
    if not restart:
        saved_cfg = {
            "mode": mode_var.get(), "first": 0 if first_var.get().startswith(("Human", "AI 1")) else 1,
            "stones": read_int(stones_var, 4, 1, 10), "top": read_ai_cfg(top_ui), "bot": read_ai_cfg(bot_ui),
        }
    board = [saved_cfg["stones"]]*6 + [0] + [saved_cfg["stones"]]*6 + [0]
    turn, game_over, animating, paused = saved_cfg["first"], False, False, False
    active_pit, active_text, hover_pit, ai_moves, move_num = None, "", None, 0, 0
    turn_start = time.perf_counter()
    log_box.delete(0, "end")
    print(f"\n=== NEW GAME ({saved_cfg['mode']}) ===")
    pause_btn.config(text="Pause", state="normal")
    ai_line1.config(text="AI info will appear after the AI plays a move.")
    ai_line2.config(text="Nodes: —  |  Time: —  |  Extra Turn: No  |  AI Moves: 0")
    draw_board()
    next_turn()

# Pause or resume the game (works in every mode)
def toggle_pause():
    global paused, pause_wait, turn_start
    if game_over:
        return
    paused = not paused
    pause_btn.config(text="Resume" if paused else "Pause")
    if paused:
        # Remember how long the Human had already been thinking, so the pause is not counted
        pause_wait = (time.perf_counter() - turn_start) if (not animating and not is_ai_turn(turn)) else None
        # While a move is animating, the pending timer is the animation itself.
        # Cancelling it would freeze the game, so the move finishes first and then the game stops.
        if not animating:
            cancel_timer()
        status_lbl.config(text="PAUSED — Click Resume", fg=GOLD)
        draw_board()
    elif not animating:
        next_turn()
        if pause_wait is not None and not is_ai_turn(turn):
            turn_start = time.perf_counter() - pause_wait
        pause_wait = None

# Update turn options, Pause button, and AI rows when playing mode changes
def on_mode_change(e=None):
    is_ai = (mode_var.get() == "AI vs AI")
    opts = ["AI 1 (Bottom)", "AI 2 (Top)"] if is_ai else ["Human (Bottom)", "AI (Top)"]
    first_combo.config(values=opts)
    first_var.set(opts[0])
    pause_btn.config(state="normal")
    top_lbl.config(text="AI 2 (Top):" if is_ai else "AI (Top):")
    bot_row.pack(fill="x", pady=(6, 0)) if is_ai else bot_row.pack_forget()

# Pack a labeled read-only combobox into a settings row
def add_combo(parent, label, var, values, width, cmd=None, fg="#94a3b8"):
    if label:
        tk.Label(parent, text=label, bg=CARD, fg=fg, font=("Segoe UI", 9, "bold" if fg != "#94a3b8" else "normal")).pack(side="left")
    cb = ttk.Combobox(parent, textvariable=var, values=values, width=width, state="readonly")
    cb.pack(side="left", padx=(3, 8))
    if cmd:
        cb.bind("<<ComboboxSelected>>", cmd)
    return cb

# Pack a labeled integer spinbox into a settings row
def add_spin(parent, label, var, lo, hi):
    tk.Label(parent, text=label, bg=CARD, fg="#94a3b8").pack(side="left")
    tk.Spinbox(parent, from_=lo, to=hi, width=3, textvariable=var).pack(side="left", padx=(3, 8))

# Build one AI settings row with matching Algorithm, Eval, Diff, Depth, and Beam controls
def make_ai_row(parent, title, color, algo, ev, diff, depth, beam):
    row = tk.Frame(parent, bg=CARD)
    lbl = tk.Label(row, text=title, bg=CARD, fg=color, width=13, anchor="w", font=("Segoe UI", 9, "bold"))
    lbl.pack(side="left")
    u = {
        "algo": tk.StringVar(value=algo), "eval": tk.StringVar(value=ev),
        "diff": tk.StringVar(value=diff), "depth": tk.StringVar(value=depth), "beam": tk.StringVar(value=beam),
    }
    def on_diff(e=None):
        if u["diff"].get() in DIFF_DEPTH:
            u["depth"].set(str(DIFF_DEPTH[u["diff"].get()]))
    add_combo(row, "", u["algo"], ALGOS, 12)
    add_combo(row, "Eval:", u["eval"], ["Basic", "Advanced"], 9)
    add_combo(row, "Diff:", u["diff"], ["Easy", "Medium", "Hard"], 7, on_diff)
    add_spin(row, "Depth:", u["depth"], 1, 7)
    add_spin(row, "Beam:", u["beam"], 1, 20)
    return row, lbl, u

# Build the complete Tkinter window and return the root widget
def build_gui(window=None):
    global root, canvas, score_lbl, status_lbl, ai_line1, ai_line2, pause_btn, log_box
    global mode_var, first_var, first_combo, stones_var, top_lbl, top_ui, bot_row, bot_ui
    root = window if window is not None else tk.Tk()
    root.title("Mancala (Kalah) AI — Simple Studio")
    root.geometry("960x770")
    root.configure(bg=BG)

    hdr = tk.Frame(root, bg=BG, padx=24, pady=10)
    hdr.pack(fill="x")
    tk.Label(hdr, text="MANCALA AI", bg=BG, fg="#f1f5f9", font=("Segoe UI", 19, "bold")).pack(side="left")
    score_lbl = tk.Label(hdr, text="AI: 0    |    YOU: 0", bg=CARD, fg=GOLD, font=("Segoe UI", 12, "bold"), padx=14, pady=6)
    score_lbl.pack(side="right")

    cfg = tk.Frame(root, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=12, pady=8)
    cfg.pack(fill="x", padx=24, pady=(0, 8))
    r1 = tk.Frame(cfg, bg=CARD)
    r1.pack(fill="x", pady=(0, 6))

    mode_var, first_var, stones_var = tk.StringVar(value="Human vs AI"), tk.StringVar(value="Human (Bottom)"), tk.StringVar(value="4")
    add_combo(r1, "Mode:", mode_var, ["Human vs AI", "AI vs AI"], 12, on_mode_change)
    first_combo = add_combo(r1, "First:", first_var, ["Human (Bottom)", "AI (Top)"], 14)
    add_spin(r1, "Stones/Pit:", stones_var, 1, 10)
    pause_btn = tk.Button(r1, text="Pause", command=toggle_pause, state="disabled", bg="#334155", fg="white", relief="flat", padx=10)
    pause_btn.pack(side="right", padx=(5, 0))
    tk.Button(r1, text="Restart", command=lambda: start_game(True), bg="#0284c7", fg="white", relief="flat", padx=10).pack(side="right", padx=(5, 0))
    tk.Button(r1, text="New Game", command=lambda: start_game(False), bg=P0_COL, fg="#022c22", relief="flat", padx=12, font=("Segoe UI", 9, "bold")).pack(side="right")

    top_row, top_lbl, top_ui = make_ai_row(cfg, "AI (Top):", P1_COL, "Alpha-Beta", "Advanced", "Medium", "4", "5")
    top_row.pack(fill="x")
    bot_row, _, bot_ui = make_ai_row(cfg, "AI 1 (Bottom):", P0_COL, "Minimax", "Basic", "Easy", "2", "5")

    status_lbl = tk.Label(root, text="Ready!", bg=CARD, fg=P0_COL, font=("Segoe UI", 11, "bold"), pady=7)
    status_lbl.pack(fill="x", padx=24, pady=(0, 8))
    canvas = tk.Canvas(root, width=900, height=300, bg=BG, highlightthickness=0)
    canvas.pack()
    canvas.bind("<Button-1>", on_click)
    canvas.bind("<Motion>", on_hover)

    info = tk.Frame(root, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=10)
    info.pack(fill="x", padx=24, pady=(10, 0))
    ai_line1 = tk.Label(info, text="AI info will appear after the AI plays a move.", bg=CARD, fg="#f1f5f9", font=("Segoe UI", 10, "bold"))
    ai_line1.pack(anchor="w")
    ai_line2 = tk.Label(info, text="Nodes: —  |  Time: —  |  Extra Turn: No  |  AI Moves: 0", bg=CARD, fg=P1_COL, font=("Segoe UI", 10))
    ai_line2.pack(anchor="w", pady=(3, 0))

    # Simple Move Log (Human & AI) mirrored to the terminal
    log_card = tk.Frame(root, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=12, pady=6)
    log_card.pack(fill="x", padx=24, pady=(8, 0))
    tk.Label(log_card, text="MOVE LOG (Human & AI)", bg=CARD, fg="#94a3b8", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 3))
    log_wrap = tk.Frame(log_card, bg=CARD)
    log_wrap.pack(fill="x")
    log_scroll = tk.Scrollbar(log_wrap)
    log_scroll.pack(side="right", fill="y")
    log_box = tk.Listbox(log_wrap, height=5, bg="#0b1220", fg="#e2e8f0", font=("Consolas", 9), borderwidth=0, highlightthickness=0, yscrollcommand=log_scroll.set)
    log_box.pack(side="left", fill="x", expand=True)
    log_scroll.config(command=log_box.yview)
    return root

if __name__ == "__main__":
    win = build_gui()
    start_game()
    win.mainloop()