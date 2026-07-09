"""
gui.py
Tkinter GUI layer for the Maze Generator project.
Handles maze size selection, drawing, and animation.
"""

import tkinter as tk
from tkinter import ttk
from maze import Maze


class MazeGeneratorApp:
    CANVAS_SIZE = 560
    PADDING = 20
    ANIMATION_DELAY_MS = 4  # lower = faster animation

    SIZE_OPTIONS = {
        "10 x 10": 10,
        "15 x 15": 15,
        "20 x 20": 20,
        "25 x 25": 25,
        "30 x 30": 30,
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Maze Generator")
        self.root.configure(bg="#1e1e2f")
        self.root.resizable(False, False)

        self.maze = None
        self.cell_size = 0
        self.animating = False
        self.wall_ids = {}  # (row, col, direction) -> canvas line id
        self.path_ids = []  # canvas ids for the drawn solution path
        self.solved = False

        self._build_ui()
        self._on_generate()

    # ---------- UI construction ----------

    def _build_ui(self):
        header = tk.Label(
            self.root, text="🧩 Maze Generator",
            font=("Segoe UI", 20, "bold"),
            bg="#1e1e2f", fg="#f5f5f5"
        )
        header.pack(pady=(15, 5))

        control_frame = tk.Frame(self.root, bg="#1e1e2f")
        control_frame.pack(pady=10)

        tk.Label(
            control_frame, text="Maze Size:",
            font=("Segoe UI", 11), bg="#1e1e2f", fg="#f5f5f5"
        ).grid(row=0, column=0, padx=5)

        self.size_var = tk.StringVar(value="20 x 20")
        size_dropdown = ttk.Combobox(
            control_frame, textvariable=self.size_var,
            values=list(self.SIZE_OPTIONS.keys()),
            state="readonly", width=10, font=("Segoe UI", 10)
        )
        size_dropdown.grid(row=0, column=1, padx=5)

        self.generate_btn = tk.Button(
            control_frame, text="Generate", command=self._on_generate,
            bg="#4caf50", fg="white", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=15, pady=5, cursor="hand2"
        )
        self.generate_btn.grid(row=0, column=2, padx=8)

        self.solve_btn = tk.Button(
            control_frame, text="Solve", command=self._on_solve,
            bg="#2196f3", fg="white", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=15, pady=5, cursor="hand2"
        )
        self.solve_btn.grid(row=0, column=3, padx=8)

        self.reset_btn = tk.Button(
            control_frame, text="Reset", command=self._on_reset,
            bg="#e53935", fg="white", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=15, pady=5, cursor="hand2"
        )
        self.reset_btn.grid(row=0, column=4, padx=8)

        self.canvas = tk.Canvas(
            self.root,
            width=self.CANVAS_SIZE + self.PADDING * 2,
            height=self.CANVAS_SIZE + self.PADDING * 2,
            bg="#2b2b3d", highlightthickness=0
        )
        self.canvas.pack(pady=15)

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(
            self.root, textvariable=self.status_var,
            font=("Segoe UI", 9), bg="#1e1e2f", fg="#9e9e9e"
        ).pack(pady=(0, 10))

    # ---------- Button handlers ----------

    def _on_generate(self):
        if self.animating:
            return

        size = self.SIZE_OPTIONS[self.size_var.get()]
        self.maze = Maze(size, size)
        self.cell_size = self.CANVAS_SIZE / size

        self.canvas.delete("all")
        self.wall_ids = {}
        self.path_ids = []
        self.solved = False
        self._draw_full_grid()
        self._set_controls_state(disabled=True)
        self.status_var.set("Generating maze...")
        self.animating = True

        # Build the full sequence of wall-removal steps first,
        # then animate them one at a time using `after`.
        self._steps = []
        self.maze.generate(animate_callback=self._record_step)
        self._animate_steps(0)

    def _on_reset(self):
        if self.animating:
            return
        self.canvas.delete("all")
        self.wall_ids = {}
        self.path_ids = []
        self.solved = False
        self.maze = None
        self.status_var.set("Canvas cleared")

    def _on_solve(self):
        if self.animating or self.maze is None:
            return
        if self.solved:
            self.status_var.set("Already solved — generate a new maze to solve again")
            return

        path = self.maze.solve_bfs()
        if not path:
            self.status_var.set("No path found!")
            return

        self.animating = True
        self._set_controls_state(disabled=True)
        self.status_var.set("Solving maze...")
        self._animate_path(path, 0)

    def _animate_path(self, path, index):
        if index >= len(path) - 1:
            self.animating = False
            self.solved = True
            self._set_controls_state(disabled=False)
            self.status_var.set(f"Solved! Path length: {len(path)} cells")
            return

        r1, c1 = path[index]
        r2, c2 = path[index + 1]
        offset = self.PADDING
        cs = self.cell_size

        x1 = offset + c1 * cs + cs / 2
        y1 = offset + r1 * cs + cs / 2
        x2 = offset + c2 * cs + cs / 2
        y2 = offset + r2 * cs + cs / 2

        line_id = self.canvas.create_line(
            x1, y1, x2, y2, fill="#ffeb3b", width=max(2, cs * 0.15), capstyle="round"
        )
        self.path_ids.append(line_id)

        self.root.after(15, self._animate_path, path, index + 1)

    # ---------- Drawing ----------

    def _record_step(self, current, next_cell):
        self._steps.append((current, next_cell))

    def _animate_steps(self, index):
        if index >= len(self._steps):
            self.animating = False
            self._set_controls_state(disabled=False)
            size = self.maze.rows
            self.status_var.set(f"Maze generated: {size} x {size}")
            self._mark_start_end()
            return

        current, next_cell = self._steps[index]
        self._erase_wall_between(current, next_cell)
        self.root.after(self.ANIMATION_DELAY_MS, self._animate_steps, index + 1)

    def _draw_full_grid(self):
        """Draw every wall of every cell (the starting fully-walled grid)."""
        offset = self.PADDING
        cs = self.cell_size
        wall_color = "#f5f5f5"

        for row in range(self.maze.rows):
            for col in range(self.maze.cols):
                x1 = offset + col * cs
                y1 = offset + row * cs
                x2 = x1 + cs
                y2 = y1 + cs

                self.wall_ids[(row, col, 'N')] = self.canvas.create_line(
                    x1, y1, x2, y1, fill=wall_color, width=2)
                self.wall_ids[(row, col, 'S')] = self.canvas.create_line(
                    x1, y2, x2, y2, fill=wall_color, width=2)
                self.wall_ids[(row, col, 'E')] = self.canvas.create_line(
                    x2, y1, x2, y2, fill=wall_color, width=2)
                self.wall_ids[(row, col, 'W')] = self.canvas.create_line(
                    x1, y1, x1, y2, fill=wall_color, width=2)

    def _erase_wall_between(self, current, next_cell):
        """Remove the canvas line(s) for the wall knocked down between two cells."""
        opposite = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
        dr = next_cell.row - current.row
        dc = next_cell.col - current.col

        if dr == -1:
            direction = 'N'
        elif dr == 1:
            direction = 'S'
        elif dc == 1:
            direction = 'E'
        else:
            direction = 'W'

        key1 = (current.row, current.col, direction)
        key2 = (next_cell.row, next_cell.col, opposite[direction])

        for key in (key1, key2):
            line_id = self.wall_ids.get(key)
            if line_id is not None:
                self.canvas.delete(line_id)
                self.wall_ids[key] = None

    def _mark_start_end(self):
        offset = self.PADDING
        cs = self.cell_size
        pad = cs * 0.2

        # Start cell (top-left) - green
        self.canvas.create_rectangle(
            offset + pad, offset + pad,
            offset + cs - pad, offset + cs - pad,
            fill="#4caf50", outline=""
        )

        # End cell (bottom-right) - red
        last_row = self.maze.rows - 1
        last_col = self.maze.cols - 1
        x1 = offset + last_col * cs
        y1 = offset + last_row * cs
        self.canvas.create_rectangle(
            x1 + pad, y1 + pad,
            x1 + cs - pad, y1 + cs - pad,
            fill="#e53935", outline=""
        )

    def _set_controls_state(self, disabled):
        state = "disabled" if disabled else "normal"
        self.generate_btn.config(state=state)
        self.reset_btn.config(state=state)
        self.solve_btn.config(state=state)