# A-Maze-ing - architecture overview

This document gives the high-level picture of the code: which classes exist,
what each one is responsible for, and how one run of the program flows
through them. The diagrams are written in [Mermaid](https://mermaid.js.org/)
and render directly on GitHub (and in `docs/tutor/index.html`, tab
"Architecture").

## 1. Two layers

```
a_maze_ing.py  config.py  output.py  display.py     <- application (not in the wheel)
--------------------------------------------------------------------------
mazegen/  cell.py  maze.py  generator.py  solver.py <- reusable package (the wheel)
```

* The **package** `mazegen` knows nothing about files, menus or colours. It
  only builds a `Maze` made of `Cell` objects and solves it. This is what a
  later project will `pip install`.
* The **application** reads the config, calls the package, writes the output
  file and offers the interactive terminal menu.

## 2. Class diagram

```mermaid
classDiagram
    direction LR

    class Cell {
        +int x
        +int y
        +dict~str,bool~ walls
        +bool visited
        +bool is_pattern
        +has_wall(direction) bool
        +open_wall(direction)
        +close_wall(direction)
        +open_directions() list~str~
        +is_dead_end() bool
        +to_hex() str
    }

    class Maze {
        +int width
        +int height
        +list~list~Cell~~ grid
        +list~Cell~ pattern_cells
        +in_bounds(x, y) bool
        +get_cell(x, y) Cell
        +all_cells() list~Cell~
        +neighbour(cell, direction) Cell|None
        +open_passage(cell, direction)
        +close_passage(cell, direction)
        +unvisited_neighbours(cell) list
        +open_neighbours(cell) list
        +can_hold_pattern() bool
        +place_42_pattern()
        +is_open_block(x0, y0) bool
        +creates_open_area(cell) bool
        +to_hex_rows() list~str~
    }

    class MazeGenerator {
        +int width
        +int height
        +tuple entry
        +tuple exit
        +bool perfect
        +int|None seed
        +Random rng
        +Maze maze
        +list~str~ path
        +bool has_pattern
        +generate() Maze
        +solve() list~str~
        -_check_pattern_conflict()
        -_carve_dfs()
        -_braid()
    }

    class solver {
        <<module>>
        +find_shortest_path(maze, start, goal) list~str~
    }

    class Config {
        +int width
        +int height
        +tuple entry
        +tuple exit
        +str output_file
        +bool perfect
        +int|None seed
        +from_file(path)$ Config
        -_parse_lines(lines)$ dict
        -_parse_int(values, key)$ int
        -_parse_coordinates(values, key)$ tuple
        -_parse_bool(values, key)$ bool
    }

    class ConfigError {
        <<exception>>
    }

    class TerminalDisplay {
        +int colour_index
        +bool show_path
        +rotate_colours() str
        +toggle_path() bool
        +render(maze, entry, exit, moves) str
        -_draw_path(squares, entry, moves)$
    }

    class output {
        <<module>>
        +write_maze_file(path, maze, entry, exit, moves)
    }

    class App {
        +Config config
        +TerminalDisplay display
        +int|None seed
        +MazeGenerator generator
        +regenerate()
        +show()
        +run() int
        -_build_generator() MazeGenerator
    }

    Maze *-- Cell : grid (width x height)
    MazeGenerator *-- Maze : builds
    MazeGenerator ..> solver : uses
    solver ..> Maze : reads
    App *-- Config
    App *-- TerminalDisplay
    App *-- MazeGenerator
    App ..> output : uses
    Config ..> ConfigError : raises
    TerminalDisplay ..> Maze : reads
    output ..> Maze : reads
```

Legend: `*--` composition (owns), `..>` dependency (uses), `$` static/class
method, `-` private helper.

## 3. One run, step by step

```mermaid
sequenceDiagram
    actor User
    participant Main as a_maze_ing.main()
    participant Cfg as Config
    participant App
    participant Gen as MazeGenerator
    participant Mz as Maze
    participant Sol as solver
    participant Out as output
    participant Disp as TerminalDisplay

    User->>Main: python3 a_maze_ing.py config.txt
    Main->>Cfg: Config.from_file("config.txt")
    Cfg-->>Main: Config (or ConfigError -> message, exit 1)
    Main->>App: App(config)
    App->>Gen: MazeGenerator(w, h, entry, exit, perfect, seed)
    App->>Gen: generate()
    Gen->>Mz: Maze(w, h)
    Gen->>Mz: place_42_pattern()
    Gen->>Gen: _carve_dfs()  (stack, open_passage)
    opt perfect == False
        Gen->>Gen: _braid()  (open one wall per dead-end)
    end
    Gen->>Sol: find_shortest_path(maze, start, goal)
    Sol-->>Gen: ["E", "S", ...]
    Gen-->>App: maze
    App->>Out: write_maze_file(output_file, maze, entry, exit, path)
    loop menu until "4" / Ctrl-D
        App->>Disp: render(maze, entry, exit, path)
        Disp-->>User: coloured maze + menu
        User->>App: 1 / 2 / 3 / 4
        alt 1 regenerate
            App->>Gen: new MazeGenerator(seed + 1).generate()
            App->>Out: write_maze_file(...)
        else 2 toggle path
            App->>Disp: toggle_path()
        else 3 colours
            App->>Disp: rotate_colours()
        end
    end
```

## 4. The generation algorithm in one picture

```mermaid
flowchart TD
    A[Maze: every wall closed] --> B{grid >= 9x7 ?}
    B -- yes --> C[place_42_pattern: mark cells visited + is_pattern]
    B -- no --> D[print 'pattern omitted']
    C --> E[stack = entry]
    D --> E
    E --> F{stack empty ?}
    F -- no --> G[current = stack top]
    G --> H{unvisited neighbour ?}
    H -- yes --> I[open wall to a random one, mark visited, push]
    I --> F
    H -- no --> J[pop = backtrack]
    J --> F
    F -- yes --> K{perfect ?}
    K -- yes --> M[BFS shortest path]
    K -- no --> L[braid: for every dead-end open one more wall unless it makes a 3x3 open area]
    L --> M
    M --> N[Maze + path]
```

## 5. Where to look for what

| Question                                   | File / function                                   |
|--------------------------------------------|---------------------------------------------------|
| How is a wall stored?                      | `mazegen/cell.py` - `Cell.walls`, `to_hex()`      |
| How do two cells share a wall coherently?  | `mazegen/maze.py` - `open_passage()`              |
| Where is the "42"?                         | `mazegen/maze.py` - `PATTERN_42`, `place_42_pattern()` |
| Where is DFS / backtracking?               | `mazegen/generator.py` - `_carve_dfs()`           |
| How do loops / no dead-ends appear?        | `mazegen/generator.py` - `_braid()`               |
| Where is the 3x3 open area rule?           | `mazegen/maze.py` - `is_open_block()`             |
| Shortest path?                             | `mazegen/solver.py` - `find_shortest_path()` (BFS) |
| Config parsing & error messages            | `config.py` - `Config.from_file()`                |
| Output file format                         | `output.py` - `write_maze_file()`                 |
| Terminal drawing & colours                 | `display.py` - `TerminalDisplay.render()`         |
| Menu loop                                  | `a_maze_ing.py` - `App.run()`                     |

## 6. Design choices worth explaining in the defense

* **Iterative DFS, not recursion.** A recursive backtracker on a 60x30 maze
  can need ~1800 nested calls, more than Python's default recursion limit
  (1000). An explicit `list` used as a stack has no such limit and makes the
  "backtracking" step visible: it is simply `stack.pop()`.
* **Pattern cells are pre-marked `visited`.** That single trick keeps DFS
  from ever entering them, so the "42" is drawn by fully closed cells with
  zero extra code in the carving loop.
* **Braiding = perfect maze + one wall per dead-end.** A perfect maze is a
  spanning tree (`edges = cells - 1`). Each extra opening adds exactly one
  loop. Removing every dead-end therefore gives many loops (>= 2 as the
  subject requires) and the no-dead-end bonus.
* **Coherence by construction.** Walls are only ever changed through
  `Maze.open_passage()` / `close_passage()`, which update both cells. The
  analyzer can never find a mismatch.
* **BFS for the shortest path.** DFS finds *a* path; BFS finds the
  *shortest* one because it explores by distance layers.
