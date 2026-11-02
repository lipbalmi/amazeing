# mazegen - reusable maze generator

`mazegen` is the standalone, importable part of the 42 *A-Maze-ing* project.
It generates mazes with the **depth-first search / backtracking** algorithm
(iterative, with an explicit stack), optionally "braids" them into a
Pac-Man-like board, and computes the shortest path with a BFS.
It has no dependency outside the Python standard library.

## Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

To rebuild the wheel from the sources (done during the evaluation):

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install build
python3 -m build --wheel          # -> dist/mazegen-1.0.0-py3-none-any.whl
```

## Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14))
maze = gen.generate()

for row in maze.to_hex_rows():    # one hexadecimal digit per cell
    print(row)
print("".join(gen.path))          # shortest path, e.g. "EESSEN..."
```

## Custom parameters

| Parameter | Type              | Meaning                                                        |
|-----------|-------------------|----------------------------------------------------------------|
| `width`   | `int`             | number of columns (>= 1; the grid needs at least 2 cells)      |
| `height`  | `int`             | number of rows                                                 |
| `entry`   | `tuple[int, int]` | `(x, y)` of the entry, `(0, 0)` is the top-left cell           |
| `exit`    | `tuple[int, int]` | `(x, y)` of the exit, must differ from the entry               |
| `perfect` | `bool`            | `True` (default): exactly one path, no loop. `False`: Pac-Man board with loops and no dead-end |
| `seed`    | `int \| None`     | same seed => same maze; `None` (default) => random             |

```python
gen = MazeGenerator(30, 20, (0, 0), (29, 19), perfect=False, seed=42)
gen.generate()
```

Invalid parameters raise `ValueError` with a readable message (size too
small, entry outside the grid, entry equal to exit, entry on the "42"
pattern...).

## Accessing the structure

After `generate()`:

```python
maze = gen.maze                 # Maze object
cell = maze.get_cell(3, 2)      # Cell at column 3, row 2 (also maze.grid[2][3])
cell.walls                      # {'N': True, 'E': False, 'S': True, 'W': False}
cell.has_wall("N")              # True
cell.to_hex()                   # '5'  (N=1 + S=4)
cell.is_pattern                 # True if the cell draws the "42"
maze.pattern_cells              # list of those cells
maze.to_hex_rows()              # ['9139...', ...]  (subject file format)
maze.open_neighbours(cell)      # [('E', Cell(4, 2, ...)), ('W', Cell(2, 2, ...))]
gen.has_pattern                 # False if the grid was too small (< 9x7)
```

Wall encoding: bit 0 = North (1), bit 1 = East (2), bit 2 = South (4),
bit 3 = West (8). A set bit means the wall is **closed**.

## Accessing a solution

```python
gen.path                        # ['E', 'E', 'S', ...]  shortest path entry -> exit
gen.solve()                     # recompute it (same result)

from mazegen import find_shortest_path
start = maze.get_cell(0, 0)
goal = maze.get_cell(5, 5)
find_shortest_path(maze, start, goal)   # any two cells
```

## Classes at a glance

* `Cell(x, y)` - walls dict, `visited`, `is_pattern`, `to_hex()`, `is_dead_end()`
* `Maze(width, height)` - `grid[y][x]`, `get_cell`, `neighbour`, `open_passage`,
  `open_neighbours`, `place_42_pattern`, `to_hex_rows`
* `MazeGenerator(...)` - `generate()`, `solve()`, `maze`, `path`, `has_pattern`
* `find_shortest_path(maze, start, goal)` - BFS, returns the moves

License: MIT (see `LICENSE.md`).
