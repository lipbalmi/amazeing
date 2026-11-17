"""mazegen - a reusable maze generator.

Example::

    from mazegen import MazeGenerator

    gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14),
                        perfect=True, seed=42)
    maze = gen.generate()
    cell = maze.get_cell(0, 0)
    print(cell.walls)
    print(maze.to_hex_rows())
    print("".join(gen.path))

The parameters and attributes are described in the package README.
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
