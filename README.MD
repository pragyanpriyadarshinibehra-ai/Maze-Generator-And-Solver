# 🧩 Maze Generator & Solver

A desktop maze generator built with Python and Tkinter. Mazes are carved with **Recursive Backtracking** and solved with **Breadth-First Search (BFS)**, all shown with a colorful animated GUI.

## Project Overview

The app draws a fully-walled grid, then "digs" a path through it using recursive backtracking (implemented iteratively with a stack) so it can handle large grids without hitting Python's recursion limit. You pick a size, hit Generate, and watch the maze carve itself in real time. Hit Solve and BFS finds the shortest route from start to end, drawn as an animated yellow trail. The start cell (top-left) is marked green and the end cell (bottom-right) is marked red.

## Features

- Random maze generation via Recursive Backtracking
- Maze solving via Breadth-First Search — guarantees the shortest path
- Selectable maze size: 10×10, 15×15, 20×20, 25×25, 30×30
- Generate button — builds a new random maze with animation
- Solve button — animates the shortest path from start to end
- Reset button — clears the canvas
- Colorful, dark-themed GUI with animated wall removal and path drawing
- Start/end cells highlighted

## Technologies Used

- **Language:** Python 3
- **Editor:** VS Code

## Libraries Used

| Library | Purpose |
|---|---|
| `tkinter` | GUI (canvas, buttons, dropdown) |
| `random` | Randomized maze carving |
| `time` / `root.after()` | Step-by-step animation |

All three are part of Python's standard library — no `pip install` needed.

## Project Structure

```
Maze-Generator/
│── main.py            # Entry point, launches the GUI
│── maze.py            # Maze class + recursive backtracking algorithm
│── gui.py             # Tkinter GUI: layout, drawing, animation
│── README.md
│── requirements.txt
```

## Installation

1. Make sure Python 3.8+ is installed:
   ```
   python --version
   ```
2. Tkinter ships with Python on Windows/macOS. On Linux, if needed:
   ```
   sudo apt-get install python3-tk
   ```
3. Clone or download this folder — no other dependencies to install.

## How to Run

From inside the `Maze-Generator` folder:

```
python main.py
```

1. Choose a maze size from the dropdown.
2. Click **Generate** to carve a new random maze (animated).
3. Click **Solve** to watch BFS find and draw the shortest path (green → red).
4. Click **Reset** to clear the canvas.
5. Change the size and generate again anytime.

## Screenshots

*(Add screenshots here after running the app, e.g. `screenshots/generated_maze.png`)*

## Suggested 2–3 Day Build Plan

**Day 1**
- Set up project folder/files
- Write `maze.py`: `Cell` class, grid setup, recursive backtracking algorithm
- Test generation logic in the console (print wall states) before touching the GUI

**Day 2**
- Build `gui.py`: canvas, size dropdown, Generate/Reset buttons
- Wire up drawing of the full grid and rendering the carved maze
- Connect `main.py` as the entry point

**Day 3**
- Add animation (step-by-step wall removal)
- Polish colors/theme, mark start & end cells
- Test different sizes, fix edge cases, write README, take screenshots
-