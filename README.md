*This project has been created as part of the 42 curriculum by alauer, tcox.*

**Table of Contents**

1) Description
2) Instructions
3) Testing
4) Configuration File
5) Maze Generation Algorithm
6) Reusable Code
7) Team and Project Management
8) Resources

# Description

**The *A-Maze-ing* project is an educational project of the 42 curriculum to get familiar with graph algorithms, randomness and building a reusable Python package.** The program reads a configuration file, generates a maze from it, writes the maze to a file in a hexadecimal wall format and shows it in the terminal. The maze is either *perfect* (exactly one path between entry and exit) or a Pac-Man-like board with loops and no dead-ends. Every maze with at least 9x7 cells contains a "42" drawn with fully closed cells.

For our implementation we split the code in two layers. The *mazegen* package holds the maze logic: a *Cell* class with four walls, a *Maze* class holding the grid of cells, the *MazeGenerator* class and a solver. The application layer around it (*a_maze_ing.py*, *config.py*, *output.py*, *display.py*) reads and checks the config, writes the output file and runs the interactive terminal menu. The maze gets carved with an iterative depth-first search (backtracking) with an explicit stack instead of recursion. For the non-perfect mode we "braid" the maze afterwards, meaning we open one extra wall at every dead-end, as long as this does not create an open 3x3 area. The shortest path is found with a breadth-first search.

**Features**

- Perfect maze (*PERFECT=True*) or Pac-Man board (*PERFECT=False*)
- Pac-Man board without any dead-end (bonus, confirmed by *maze_analyzer.py --max-dead-ends 0*)
- Reproducible mazes with *SEED*
- "42" pattern in the middle of the maze, drawn in grey
- Terminal display with coloured walls, entry (magenta), exit (red) and shortest path (cyan)
- Interactive menu: re-generate, show/hide the path, rotate the wall colours
- *mazegen* package as wheel at the root of the repository

# Instructions

The program itself only needs Python 3.10 or later, no packages. The development tools (flake8, mypy, pytest, build) are installed into a virtual environment with *make install*.

**Makefile**

*make install* - create *.venv* and install the development tools

*make run* - run the program with *config.txt* (use *make run CONFIG=other.txt* for another file)

*make debug* - run the program inside pdb

*make lint* - flake8 and mypy with the flags required by the subject

*make lint-strict* - flake8 and mypy --strict

*make test* - run the pytest tests

*make analyze* - check *maze.txt* with *maze_analyzer.py* (no dead-end allowed)

*make build* - build the *mazegen* package and copy the wheel to the root of the repository

*make clean* - remove caches and build files

**Usage**

```bash
python3 a_maze_ing.py config.txt
```

The program generates the maze, writes it to *OUTPUT_FILE* and prints it with a menu:

```
1. Re-generate a new maze
2. Show / Hide the shortest path
3. Rotate the wall colours
4. Quit
```

Re-generating uses *SEED + 1* if a seed is set (otherwise a new random maze) and overwrites the output file. *Ctrl+D* or *Ctrl+C* quit the program as well.

**Output file**

One hexadecimal digit per cell, one row per line. A closed wall sets its bit: North = 1, East = 2, South = 4, West = 8. After an empty line follow the entry, the exit and the shortest path as N/E/S/W letters, every line ends with *\n*.

```
91395539555539515113
86c693c69553c43c56aa
...

0,0
19,14
SSSSSESWSSEEEESSWSEEEENEEEEEESEESSENESSEE
```

# Testing

Run everything from the root of the repository.

**1. Setup**

```bash
make install
source .venv/bin/activate
```

**2. Norm and types** - both should end with *Success: no issues found* and no flake8 output.

```bash
make lint
make lint-strict
```

**3. Unit tests** - should show all tests as passed. They cover config parsing (valid file, comments, optional seed, every invalid value), the output file format checked with *maze_analyzer.py*, the display and the generator (closed outer border, coherent walls, closed "42" cells, all cells reachable, no loop in perfect mode, no dead-end and no open 3x3 area in Pac-Man mode, same seed gives the same maze, path really leads from entry to exit, small mazes without "42", invalid parameters).

```bash
make test
```

**4. Pac-Man board (default)** - the default *config.txt* uses *PERFECT=False*. Quit with *4* and check the file:

```bash
make run
python3 maze_analyzer.py maze.txt --max-dead-ends 0
```

Expected: *Wall coherence: OK*, *Dead-ends: 0 real* and a verdict starting with *Pac-Man-USABLE* and ending with *bonus-grade (perfectly braided)*. Without *--max-dead-ends 0* the analyzer uses the subject limit of 2 dead-ends.

**5. Perfect maze** - create a second config:

```bash
cat > perfect.txt << EOF
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=perfect_maze.txt
PERFECT=True
SEED=42
EOF
python3 a_maze_ing.py perfect.txt
python3 maze_analyzer.py perfect_maze.txt
```

Expected: *Independent loops: 0* and the verdict *PERFECT maze: a single path, no loop -> matches PERFECT=True*.

**6. Seed reproducibility** - run the same config twice and compare (quit with *4* directly, re-generating changes the seed):

```bash
python3 a_maze_ing.py config.txt && cp maze.txt first_maze.txt
python3 a_maze_ing.py config.txt && diff maze.txt first_maze.txt && echo SAME
```

Expected: *SAME*. Removing the *SEED* line gives a different maze on every run.

**7. Menu** - start *make run* and try *1* (new maze, the seed in the info line goes up by one), *2* (path disappears and comes back), *3* (wall colour changes, the name gets printed), an invalid input like *9* (message, no crash) and *Ctrl+D* (clean exit).

**8. Error handling** - edit *perfect.txt* line by line (or create small files) and run *python3 a_maze_ing.py perfect.txt*. The program should never show a traceback and should exit with code 1 (check with *echo $?*):

| Change                         | Expected message                                                          |
|--------------------------------|---------------------------------------------------------------------------|
| no argument                    | *Usage: python3 a_maze_ing.py config.txt*                                 |
| *python3 a_maze_ing.py nope*   | *configuration file not found: nope*                                      |
| *WIDTH=abc*                    | *WIDTH must be an integer, got 'abc'*                                     |
| *WIDTH=0*                      | *WIDTH must be at least 1, got 0*                                         |
| line *WIDTH* without *=*       | *line 1: expected KEY=VALUE, got 'WIDTH'*                                 |
| *HEIGHT* line removed          | *missing mandatory key: HEIGHT*                                           |
| *ENTRY=0*                      | *ENTRY must look like x,y, got '0'*                                       |
| *PERFECT=maybe*                | *PERFECT must be True or False, got 'maybe'*                              |
| *EXIT=0,0*                     | *ENTRY and EXIT must be different cells*                                  |
| *EXIT=20,14*                   | *EXIT 20,14 is outside the maze (0..19, 0..14)*                           |
| *EXIT=7,5* (20x15 grid)        | *EXIT 7,5 is on the '42' pattern, choose another cell*                    |
| *OUTPUT_FILE=/nonexistent/x*   | *cannot write the output file: ...*                                       |
| *WIDTH=1*, *HEIGHT=1*          | *the maze needs at least 2 cells*                                         |

A maze smaller than 9x7 (e.g. *WIDTH=5*, *HEIGHT=5*, *EXIT=4,4*) still gets generated, but prints *the maze is too small for the '42' pattern (needs at least 9x7 cells), pattern omitted.*

**9. Package** - build the package again from the sources in a fresh virtual environment and use it outside the repository:

```bash
deactivate
rm -rf dist /tmp/mazegen_venv
python3 -m venv /tmp/mazegen_venv
source /tmp/mazegen_venv/bin/activate
pip install build
python3 -m build
pip install dist/mazegen-1.0.0-py3-none-any.whl
cd /tmp && python3 -c "
from mazegen import MazeGenerator
gen = MazeGenerator(20, 15, (0, 0), (19, 14), seed=42)
gen.generate()
print(gen.maze.to_hex_rows()[0], ''.join(gen.path))"
```

Expected: one row of hex digits and a path made of N/E/S/W. *python3 -m build* creates both *mazegen-1.0.0.tar.gz* and *mazegen-1.0.0-py3-none-any.whl* in *dist/*.

**10. Cleanup**

```bash
make clean
rm -f perfect.txt *_maze.txt maze.txt
```

# Configuration File

One *KEY=VALUE* pair per line. Empty lines and lines starting with *#* are ignored, keys are case-insensitive and spaces around keys and values are removed.

| Key           | Mandatory | Format                     | Example               |
|---------------|-----------|----------------------------|-----------------------|
| *WIDTH*       | yes       | integer >= 1, columns      | *WIDTH=20*            |
| *HEIGHT*      | yes       | integer >= 1, rows         | *HEIGHT=15*           |
| *ENTRY*       | yes       | *x,y*, 0,0 is the top left | *ENTRY=0,0*           |
| *EXIT*        | yes       | *x,y*, different to entry  | *EXIT=19,14*          |
| *OUTPUT_FILE* | yes       | file name, not empty       | *OUTPUT_FILE=maze.txt*|
| *PERFECT*     | yes       | *True* or *False*          | *PERFECT=False*       |
| *SEED*        | no        | integer                    | *SEED=42*             |

The grid needs at least 2 cells, the "42" needs at least 9x7 cells. Entry and exit have to be inside the grid and must not be on one of the "42" cells. The default *config.txt*:

```
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

# Maze Generation Algorithm

**Depth-first search (recursive backtracker), iterative with a stack**

1) All cells start with four closed walls. If the grid is big enough, the "42" cells get placed in the middle and marked as visited, so the algorithm never enters them and they stay closed.
2) The entry cell is marked as visited and pushed on the stack.
3) As long as the stack is not empty, we look at the cell on top. If it has unvisited neighbours, we pick a random one, open the wall between them (on both cells, so the walls stay coherent), mark it as visited and push it. If not, we pop the cell, which is the "backtracking".
4) When the stack is empty every reachable cell was visited exactly once, so the result is a spanning tree, meaning a perfect maze.

**Braiding (PERFECT=False)**

All cells get shuffled, and for every dead-end we try its closed walls in random order. A wall is opened unless the neighbour is a "42" cell or the opening creates a fully open 3x3 area. As any new open 3x3 area has to contain the wall we just opened, it is enough to check the 3x3 blocks around the current cell. Every opened wall creates a loop, so in the end there are no dead-ends left (except next to the "42") and many independent routes.

**Shortest path**

A breadth-first search with a *deque* explores the maze layer by layer from the entry. The first time it reaches the exit, the path is a shortest one. For every visited cell we store where we came from and in which direction, and walk this chain back from the exit to build the path.

**Why this algorithm?**

- It is simple to understand and to trace by hand: one stack, one loop, one random choice.
- With an explicit stack there is no recursion, so big mazes cant hit the recursion limit.
- It produces long, winding corridors with few short dead-ends, which looks like a "real" maze and works well as a base for braiding.
- It directly results in a spanning tree, so the perfect mode needs nothing extra.
- The *Cell*/*Grid* structure from *Mazes for Programmers* fits it naturally.

# Reusable Code

The whole *mazegen* package is reusable: *Cell*, *Maze*, *MazeGenerator* and *find_shortest_path*. It does not know anything about files, menus or colours, that is all in the application layer. The package is built with *pyproject.toml* and the wheel *mazegen-1.0.0-py3-none-any.whl* is at the root of the repository. It is under the MIT license (*LICENSE.md*), the package documentation is in *docs/MAZEGEN_USAGE.md*.

**Installation**

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

**Basic example**

```python
from mazegen import MazeGenerator

gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14))
maze = gen.generate()
for row in maze.to_hex_rows():
    print(row)
print("".join(gen.path))
```

**Custom parameters**

```python
gen = MazeGenerator(30, 20, (0, 0), (29, 19), perfect=False, seed=42)
```

*width*, *height* - size in cells; *entry*, *exit* - *(x, y)* tuples; *perfect* - *True* (default) for one path, *False* for loops and no dead-ends; *seed* - integer for a reproducible maze, *None* (default) for a random one. Invalid parameters raise a *ValueError*.

**Accessing the structure**

```python
maze = gen.maze
cell = maze.get_cell(3, 2)
cell.walls
cell.has_wall("N")
cell.to_hex()
cell.is_pattern
maze.pattern_cells
maze.open_neighbours(cell)
```

*maze.grid[y][x]* is the cell at column x and row y, *cell.walls* is a dict like *{'N': True, 'E': False, 'S': True, 'W': False}* (*True* = closed). *gen.has_pattern* is *False* if the grid was too small for the "42".

**Accessing a solution**

```python
gen.path
gen.solve()

from mazegen import find_shortest_path
find_shortest_path(maze, maze.get_cell(0, 0), maze.get_cell(5, 5))
```

*gen.path* is the shortest path from entry to exit as a list like *['E', 'E', 'S']*, *find_shortest_path* works for any two cells.

# Team and Project Management

**Roles**

*alauer* - application layer: config parsing and error handling, output file, terminal display and menu, Makefile.

*tcox* - main logic: the *mazegen* package with *Cell*, *Maze*, the generator and the solver.

We split the work like this, but we both tried to get familiar with every part of the project, so each of us can explain the whole code.

**Planning and how it evolved**

1) Repository setup and git workflow: branches, pull requests, syncing branches with main, learning rebasing.
2) Program taking the config file as argument, parsing it into a dictionary and handling errors (invalid config, file not found, bad syntax).
3) Research on the class structure with *Mazes for Programmers*, which gave us the *Cell* and *Grid* (our *Maze*) classes.
4) Figuring out the output format early, because otherwise we couldnt test if anything works.
5) Comparing generation algorithms and choosing DFS backtracking.
6) Validity rules (entry/exit, no isolated cells, closed border, coherent walls), the "42" pattern and the shortest path.
7) Terminal display and menu.
8) Makefile, flake8, mypy, venv, tests and the package.

The plan started with the config and the git workflow, but it turned out that the class structure and the output format had to be clear first, as everything else depends on them. The impossible parameter checks (entry on the "42", too small mazes) moved to the end, as they only made sense once the generator worked. The Pac-Man mode of the updated subject was added later as braiding on top of the perfect maze, so the generator itself didnt need to change.

**What worked well**

- Splitting into the *mazegen* package and the application layer, we could work in parallel without many conflicts.
- Deciding on the output format early, as it let us check every maze with *maze_analyzer.py*.
- Keeping the code at the level of the Python modules we did before (classes, lists, dicts, no recursion).

**What could be improved**

- Git took more time than planned, especially keeping branches in sync and rebasing.
- We should have written tests earlier instead of at the end.
- The display could be extended with MiniLibX instead of only the terminal.

**Tools**

git and GitHub (branches, pull requests), venv, flake8, mypy, pytest, build, pdb, the provided *maze_analyzer.py*.

# Resources

Maze generation:
<https://pragprog.com/titles/jbmaze/mazes-for-programmers/>
<https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap>
<https://en.wikipedia.org/wiki/Maze_generation_algorithm>

Breadth-first search:
<https://en.wikipedia.org/wiki/Breadth-first_search>
<https://docs.python.org/3/library/collections.html#collections.deque>

Spanning trees:
<https://en.wikipedia.org/wiki/Spanning_tree>

Packaging and license:
<https://packaging.python.org/en/latest/tutorials/packaging-projects/>
<https://choosealicense.com/licenses/mit/>

Python tools:
<https://docs.python.org/3/library/pdb.html>
<https://mypy.readthedocs.io/>
<https://docs.pytest.org/>

Other A-Maze-ing implementations we looked at:
<https://github.com/r3dBust3r/42-a-maze-ing>
<https://github.com/Azeroual0101/Amazeing>
<https://github.com/c3c4d4/amazeing>
<https://github.com/lscarpul/amazeing>

**AI**
We used Anthropic Claude (Sonnet, Opus) to assist us in creating this project. Because we wanted to deepen our OOP knowledge,
we mainly focused on getting assistance in moving away from our C-style structural/procedural approach. The most extensive use
was for debugging, planning and making sense of things. 
