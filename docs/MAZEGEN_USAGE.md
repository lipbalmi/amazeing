# mazegen

**mazegen is the reusable part of the 42 A-Maze-ing project.** It generates mazes with an iterative depth-first search (backtracking), can turn them into a Pac-Man-like board without dead-ends and finds the shortest path between entry and exit with a breadth-first search. It only uses the Python standard library.

## Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

Building the package from the sources:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install build
python3 -m build
```

The wheel and the source archive end up in `dist/`.

## Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14))
maze = gen.generate()

for row in maze.to_hex_rows():
    print(row)
print("".join(gen.path))
```

## Custom parameters

| Parameter | Type              | Meaning                                                              |
|-----------|-------------------|----------------------------------------------------------------------|
| `width`   | `int`             | number of columns                                                    |
| `height`  | `int`             | number of rows (the grid needs at least 2 cells)                     |
| `entry`   | `tuple[int, int]` | `(x, y)` of the entry, `(0, 0)` is the top left cell                 |
| `exit`    | `tuple[int, int]` | `(x, y)` of the exit, has to be different from the entry             |
| `perfect` | `bool`            | `True` (default): exactly one path. `False`: loops and no dead-ends  |
| `seed`    | `int` or `None`   | same seed gives the same maze, `None` (default) gives a random one   |

```python
gen = MazeGenerator(30, 20, (0, 0), (29, 19), perfect=False, seed=42)
gen.generate()
```

Invalid parameters raise a `ValueError` with a readable message (grid too small, entry/exit outside the grid, entry equal to exit, entry/exit on the "42" pattern).

## Accessing the structure

After `generate()`:

| Access                       | Returns                                                          |
|------------------------------|------------------------------------------------------------------|
| `gen.maze`                   | the `Maze` object                                                |
| `maze.get_cell(x, y)`        | the `Cell` at column x, row y (same as `maze.grid[y][x]`)        |
| `cell.walls`                 | e.g. `{'N': True, 'E': False, 'S': True, 'W': False}`            |
| `cell.has_wall("N")`         | `True` if the wall is closed                                     |
| `cell.to_hex()`              | the walls as one hex digit (N=1, E=2, S=4, W=8, closed = bit set) |
| `cell.is_pattern`            | `True` if the cell is part of the "42"                           |
| `maze.pattern_cells`         | all cells of the "42"                                            |
| `maze.open_neighbours(cell)` | `(direction, cell)` pairs reachable from `cell`                  |
| `maze.to_hex_rows()`         | one string of hex digits per row                                 |
| `gen.has_pattern`            | `False` if the grid was too small for the "42" (less than 9x7)   |

## Accessing a solution

| Access                                  | Returns                                         |
|-----------------------------------------|-------------------------------------------------|
| `gen.path`                              | shortest path entry to exit, e.g. `['E', 'S']`  |
| `gen.solve()`                           | computes the shortest path again                |
| `find_shortest_path(maze, start, goal)` | shortest path between any two cells             |

```python
from mazegen import find_shortest_path

path = find_shortest_path(maze, maze.get_cell(0, 0), maze.get_cell(5, 5))
```

## License

MIT, see `LICENSE.md`.
