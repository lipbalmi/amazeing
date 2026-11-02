"""mazegen - a small, reusable maze generator (42 A-Maze-ing project).

Quick start::

    from mazegen import MazeGenerator

    gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14),
                        perfect=True, seed=42)
    maze = gen.generate()

    # The structure: a grid of Cell objects, maze.grid[y][x]
    cell = maze.get_cell(0, 0)
    print(cell.walls)          # {'N': True, 'E': False, 'S': True, 'W': True}
    print(maze.to_hex_rows())  # ['9139...', ...] one hex digit per cell

    # A solution: shortest path from entry to exit as N/E/S/W letters
    print(gen.path)            # ['E', 'E', 'S', ...]
    print("".join(gen.path))   # 'EES...'

Parameters:
    width, height   size of the grid in cells (>= 1, at least 2 cells)
    entry, exit     (x, y) tuples, inside the grid and different
    perfect         True  -> exactly one path between entry and exit
                    False -> Pac-Man board: loops, no dead-end (default True)
    seed            int for a reproducible maze, None for a random one

Attributes available after ``generate()``:
    gen.maze        the Maze object (grid, pattern_cells, to_hex_rows())
    gen.path        list of moves, shortest path entry -> exit
    gen.has_pattern True if the grid was big enough for the "42" pattern
                    (needs at least 9 x 7 cells)

Wall encoding (``Cell.to_hex()``): bit 0 = North, 1 = East, 2 = South,
3 = West; a set bit means the wall is closed.
"""

from mazegen.cell import Cell
from mazegen.generator import MazeGenerator
from mazegen.maze import DIRECTIONS, OPPOSITE, Maze
from mazegen.solver import find_shortest_path

__all__ = [
    "Cell", "Maze", "MazeGenerator", "find_shortest_path",
    "DIRECTIONS", "OPPOSITE",
]
__version__ = "1.0.0"
