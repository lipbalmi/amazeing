"""The MazeGenerator class: iterative DFS backtracking + optional braiding."""

import random
from typing import Optional

from mazegen.cell import Cell
from mazegen.maze import DIRECTIONS, Maze
from mazegen.solver import find_shortest_path


class MazeGenerator:
    """Generate a maze with the depth-first search (backtracking) algorithm.

    Example::

        gen = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=True, seed=42)
        maze = gen.generate()
        print(maze.to_hex_rows())
        print(gen.path)        # e.g. ['E', 'S', 'S', ...]

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: (x, y) of the entry cell.
        exit: (x, y) of the exit cell.
        perfect: True for a single path (no loop), False for a Pac-Man
            board with loops and no dead-end.
        seed: The seed given to ``random.Random`` (None = random maze).
        maze: The generated Maze (filled by ``generate``).
        path: Shortest path from entry to exit as N/E/S/W letters.
        has_pattern: True if the "42" pattern fitted in the grid.
    """

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int], exit: tuple[int, int],
                 perfect: bool = True, seed: Optional[int] = None) -> None:
        """Check the parameters and prepare the random generator.

        Raises:
            ValueError: If the size is too small or entry/exit are invalid.
        """
        if width < 1 or height < 1:
            raise ValueError("WIDTH and HEIGHT must be at least 1")
        if width * height < 2:
            raise ValueError("the maze needs at least 2 cells")
        for name, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError(
                    f"{name} {x},{y} is outside the maze "
                    f"(0..{width - 1}, 0..{height - 1})")
        if entry == exit:
            raise ValueError("ENTRY and EXIT must be different cells")
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self.rng = random.Random(seed)
        self.maze = Maze(width, height)
        self.path: list[str] = []
        self.has_pattern = False

    # ---- public API -----------------------------------------------------
    def generate(self) -> Maze:
        """Build a new maze and compute its shortest path.

        Returns:
            The generated Maze (also available as ``self.maze``).

        Raises:
            ValueError: If the entry or the exit lands on the "42" pattern.
        """
        self.maze = Maze(self.width, self.height)
        self.has_pattern = self.maze.can_hold_pattern()
        if self.has_pattern:
            self.maze.place_42_pattern()
            self._check_pattern_conflict()
        self._carve_dfs()
        if not self.perfect:
            self._braid()
        self.path = self.solve()
        return self.maze

    def solve(self) -> list[str]:
        """Return the shortest path from entry to exit (N/E/S/W letters)."""
        start = self.maze.get_cell(*self.entry)
        goal = self.maze.get_cell(*self.exit)
        return find_shortest_path(self.maze, start, goal)

    # ---- internals ------------------------------------------------------
    def _check_pattern_conflict(self) -> None:
        """Raise ValueError if entry or exit is a closed "42" cell."""
        for name, (x, y) in (("ENTRY", self.entry), ("EXIT", self.exit)):
            if self.maze.get_cell(x, y).is_pattern:
                raise ValueError(
                    f"{name} {x},{y} is on the '42' pattern, "
                    f"choose another cell")

    def _carve_dfs(self) -> None:
        """Carve passages with depth-first search and an explicit stack.

        Starting from the entry, we repeatedly look at the cell on top of
        the stack. If it has an unvisited neighbour we open the wall to a
        random one and push it; otherwise we pop (this is the
        "backtracking"). Pattern cells are already marked visited, so they
        are never entered and keep their four walls.
        """
        start = self.maze.get_cell(*self.entry)
        start.visited = True
        stack: list[Cell] = [start]
        while stack:
            current = stack[-1]
            candidates = self.maze.unvisited_neighbours(current)
            if candidates:
                direction, next_cell = self.rng.choice(candidates)
                self.maze.open_passage(current, direction)
                next_cell.visited = True
                stack.append(next_cell)
            else:
                stack.pop()

    def _braid(self) -> None:
        """Remove dead-ends by opening one extra wall for each of them.

        Every opened wall adds a loop, which turns the perfect maze into a
        Pac-Man-like board. A wall is not opened when the neighbour is a
        "42" cell, or when it would create a fully open 3x3 area.
        """
        cells = self.maze.all_cells()
        self.rng.shuffle(cells)
        for cell in cells:
            if cell.is_pattern or not cell.is_dead_end():
                continue
            candidates: list[str] = []
            for direction in DIRECTIONS:
                other = self.maze.neighbour(cell, direction)
                if other is None or other.is_pattern:
                    continue
                if cell.has_wall(direction):
                    candidates.append(direction)
            self.rng.shuffle(candidates)
            for direction in candidates:
                self.maze.open_passage(cell, direction)
                other = self.maze.neighbour(cell, direction)
                if (self.maze.creates_open_area(cell)
                        or (other is not None
                            and self.maze.creates_open_area(other))):
                    self.maze.close_passage(cell, direction)
                else:
                    break
