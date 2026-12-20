# Mancala (Kalah) AI

Course C-AI 311 (Introduction to AI), Project 11.
A Kalah game with a GUI and five AI players: Minimax, Alpha-Beta, Expectimax, Beam Search and Greedy.

## Team

| Name | ID | Role |
| --- | --- | --- |
| Basmala Reda Dewidar | 24-101502 | Leader |
| Hana Ahmed EzzElDin | 24-101336 | Member |
| Badr Ahmed Ouda | 24-101338 | Member |
| Marwan Walid Kandil |  24-101070 | Member |
| Omar Khattab |  24-101227 | Member |
| Mohamed Tamer | 24-101110 | Member |

## Install

1. Install Python 3.9 or newer from https://www.python.org/downloads/ (tick "Add Python to PATH" on Windows).
2. Download or clone this project and open a terminal in its folder.
3. Install the requirements (there are no extra packages, so this only checks):
   `pip install -r requirements.txt`
4. Linux only: `sudo apt install python3-tk`

## Run

- GUI (recommended): `python gui_simple.py`
  1. Choose the mode: Human vs AI or AI vs AI.
  2. Choose the algorithm, evaluation (Basic or Advanced), depth, beam width, first player and stones per pit.
  3. Click **New Game**. Use **Pause**, **Restart** and **New Game** during play.
  4. The panel under the board shows the AI move, nodes visited, time and extra turns. The log lists every move.
- Terminal: `python main.py`

## Files

| File | Content |
| --- | --- |
| `gui_simple.py` | Tkinter GUI |
| `main.py` | Terminal game |
| `minimax.py` | Minimax |
| `final_AI_project.py` | Alpha-Beta (selected approach) |
| `ExpectiMax.py` | Expectimax |
| `Beam.py` | Beam Search |
| `greedy_agent_code.py` | Greedy |
| `evaluation2.py` | Basic and Advanced evaluation |
| `Report.pdf` | Documentation and results |
