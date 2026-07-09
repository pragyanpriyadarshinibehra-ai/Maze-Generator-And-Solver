"""
maze.py
Core maze generation logic using the Recursive Backtracking algorithm.
(Implemented iteratively with a stack to avoid Python recursion limits
 on large mazes.)
"""

import random
from collections import deque


class Cell:
    """A single cell in the maze grid. Each cell has 4 walls."""

    def __init__(self, row, col):
        self.row = row
        self.col = col
        # All walls start intact
        self.walls = {'N': True, 'S': True, 'E': True, 'W': True}
        self.visited = False


class Maze:
    """Represents the maze grid and handles generation."""

    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = [[Cell(r, c) for c in range(cols)] for r in range(rows)]

    def get_cell(self, row, col):
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_unvisited_neighbors(self, cell):
        """Return list of (direction, neighbor_cell) for unvisited neighbors."""
        neighbors = []
        directions = [('N', -1, 0), ('S', 1, 0), ('E', 0, 1), ('W', 0, -1)]
        for direction, dr, dc in directions:
            neighbor = self.get_cell(cell.row + dr, cell.col + dc)
            if neighbor and not neighbor.visited:
                neighbors.append((direction, neighbor))
        return neighbors

    @staticmethod
    def remove_walls(current, direction, neighbor):
        """Knock down the wall between current cell and neighbor."""
        opposite = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
        current.walls[direction] = False
        neighbor.walls[opposite[direction]] = False

    def generate(self, start_row=0, start_col=0, animate_callback=None):
        """
        Generate the maze using recursive backtracking.

        animate_callback (optional): a function called as
            animate_callback(current_cell, next_cell)
        each time a wall is knocked down — useful for step-by-step
        animation in the GUI.
        """
        stack = []
        current = self.get_cell(start_row, start_col)
        current.visited = True
        stack.append(current)

        while stack:
            current = stack[-1]
            neighbors = self.get_unvisited_neighbors(current)

            if neighbors:
                direction, next_cell = random.choice(neighbors)
                next_cell.visited = True
                self.remove_walls(current, direction, next_cell)
                stack.append(next_cell)

                if animate_callback:
                    animate_callback(current, next_cell)
            else:
                stack.pop()

    def reset(self):
        """Restore every cell to its initial (all walls intact) state."""
        for row in self.grid:
            for cell in row:
                cell.walls = {'N': True, 'S': True, 'E': True, 'W': True}
                cell.visited = False

    def solve_bfs(self, start=(0, 0), end=None):
        """
        Solve the maze using Breadth-First Search (guarantees the
        shortest path). Returns a list of (row, col) tuples from
        start to end, or an empty list if no path exists.
        """
        if end is None:
            end = (self.rows - 1, self.cols - 1)

        start_key = start
        end_key = end

        visited = {start_key}
        parent = {start_key: None}
        queue = deque([start_key])

        directions = [('N', -1, 0), ('S', 1, 0), ('E', 0, 1), ('W', 0, -1)]

        while queue:
            row, col = queue.popleft()
            if (row, col) == end_key:
                break

            current = self.get_cell(row, col)
            for direction, dr, dc in directions:
                if current.walls[direction]:
                    continue  # wall blocks this move
                next_key = (row + dr, col + dc)
                if next_key in visited or self.get_cell(*next_key) is None:
                    continue
                visited.add(next_key)
                parent[next_key] = (row, col)
                queue.append(next_key)

        if end_key not in parent:
            return []  # no path found (shouldn't happen on a valid maze)

        # Reconstruct path by walking parents backwards
        path = []
        node = end_key
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        return path