"""
main.py
Entry point for the Maze Generator application.
Run this file to launch the GUI:  python main.py
"""

import tkinter as tk
from gui import MazeGeneratorApp


def main():
    root = tk.Tk()
    MazeGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()