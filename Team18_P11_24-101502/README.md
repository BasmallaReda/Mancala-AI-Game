# Mancala (Kalah) AI

**Course:** C-AI 311 – Introduction to AI  
**Project:** 11

A Kalah game featuring a graphical user interface (GUI) and five AI players: Minimax, Alpha-Beta Pruning, Expectimax, Beam Search, and Greedy.

## Team Members

| Name | ID | Role |
|---|---|---|
| Basmala Reda Dewidar | 24-101502 | Leader |
| Hana Ahmed EzzElDin | 24-101336 | Member |
| Badr Ahmed Ouda | 24-101338 | Member |
| Marwan Walid Kandil | 24-101070 | Member |
| Omar Khattab | 24-101227 | Member |
| Mohamed Tamer | 24-101110 | Member |

## Installation

1. Install **Python 3.9 or newer** from [python.org](https://www.python.org/downloads/). On Windows, make sure to select **Add Python to PATH** during installation.
2. Download or clone the project and open a terminal in the project directory.
3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. **Linux only:** Install Tkinter if it is not already available:

   ```bash
   sudo apt install python3-tk
   ```

## Running the Project

### GUI (Recommended)

Run:

```bash
python gui_simple.py
```

1. Select the game mode: **Human vs AI** or **AI vs AI**.
2. Configure the AI algorithm, evaluation function (Basic or Advanced), search depth, beam width, first player, and initial stones per pit.
3. Click **New Game** to start.
4. Use **Pause**, **Restart**, or **New Game** during gameplay.
5. Monitor AI performance through the displayed move, visited nodes, execution time, and extra turns. The move log records the game history.

### Terminal

Run:

```bash
python main.py
```

## Project Files

| File | Description |
|---|---|
| `gui_simple.py` | Tkinter graphical interface |
| `main.py` | Terminal-based game |
| `minimax.py` | Minimax algorithm |
| `final_AI_project.py` | Alpha-Beta Pruning (selected approach) |
| `ExpectiMax.py` | Expectimax algorithm |
| `Beam.py` | Beam Search algorithm |
| `greedy_agent_code.py` | Greedy algorithm |
| `evaluation2.py` | Basic and Advanced evaluation functions |
| `Report.pdf` | Project documentation and results |
