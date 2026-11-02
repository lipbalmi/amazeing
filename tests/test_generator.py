"""Tests for the mazegen package (Cell, Maze, MazeGenerator, solver)."""

from collections import deque

import pytest

from mazegen import DIRECTIONS, OPPOSITE, Cell, Maze, MazeGenerator


def reachable_count(maze: Maze, start: Cell) -> int:
    """Count the cells reachable from ``start`` (independent BFS)."""
    seen = {start}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for _, other in maze.open_neighbours(cell):
            if other not in seen:
                seen.add(other)
                queue.append(other)
    return len(seen)


def open_passages(maze: Maze) -> int:
    """Count every open wall once (each passage is shared by two cells)."""
    total = 0
    for cell in maze.all_cells():
        if not cell.has_wall("E") and maze.neighbour(cell, "E") is not None:
            total += 1
        if not cell.has_wall("S") and maze.neighbour(cell, "S") is not None:
            total += 1
    return total


# ---- Cell -----------------------------------------------------------------
def test_cell_hex_encoding() -> None:
    cell = Cell(0, 0)
    assert cell.to_hex() == "f"
    cell.open_wall("S")
    cell.open_wall("W")
    assert cell.to_hex() == "3"          # N(1) + E(2)
    assert cell.open_directions() == ["S", "W"]
    assert not cell.is_dead_end()
    cell.close_wall("W")
    assert cell.is_dead_end()


# ---- Maze -----------------------------------------------------------------
def test_open_passage_is_coherent() -> None:
    maze = Maze(3, 3)
    centre = maze.get_cell(1, 1)
    maze.open_passage(centre, "E")
    assert not centre.has_wall("E")
    assert not maze.get_cell(2, 1).has_wall("W")
    maze.close_passage(centre, "E")
    assert centre.has_wall("E") and maze.get_cell(2, 1).has_wall("W")


def test_neighbour_outside_is_none() -> None:
    maze = Maze(2, 2)
    assert maze.neighbour(maze.get_cell(0, 0), "N") is None
    assert maze.neighbour(maze.get_cell(0, 0), "E") is maze.get_cell(1, 0)


def test_pattern_needs_minimum_size() -> None:
    assert not Maze(8, 7).can_hold_pattern()
    assert not Maze(9, 6).can_hold_pattern()
    assert Maze(9, 7).can_hold_pattern()


# ---- MazeGenerator --------------------------------------------------------
@pytest.mark.parametrize("perfect", [True, False])
def test_structure_is_valid(perfect: bool) -> None:
    gen = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=perfect, seed=1)
    maze = gen.generate()
    assert gen.has_pattern
    # outer border closed
    for cell in maze.all_cells():
        if cell.x == 0:
            assert cell.has_wall("W")
        if cell.x == maze.width - 1:
            assert cell.has_wall("E")
        if cell.y == 0:
            assert cell.has_wall("N")
        if cell.y == maze.height - 1:
            assert cell.has_wall("S")
    # coherence: both sides of a wall agree
    for cell in maze.all_cells():
        for direction in DIRECTIONS:
            other = maze.neighbour(cell, direction)
            if other is not None:
                assert cell.has_wall(direction) == \
                    other.has_wall(OPPOSITE[direction])
    # pattern cells fully closed, everything else reachable
    for cell in maze.pattern_cells:
        assert cell.to_hex() == "f"
    normal = maze.width * maze.height - len(maze.pattern_cells)
    assert reachable_count(maze, maze.get_cell(0, 0)) == normal


def test_perfect_maze_has_no_loop() -> None:
    gen = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=True, seed=5)
    maze = gen.generate()
    normal = maze.width * maze.height - len(maze.pattern_cells)
    # a spanning tree has exactly (nodes - 1) edges
    assert open_passages(maze) == normal - 1


def test_pacman_maze_has_loops_and_no_dead_end() -> None:
    gen = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=False, seed=5)
    maze = gen.generate()
    normal = maze.width * maze.height - len(maze.pattern_cells)
    loops = open_passages(maze) - normal + 1
    assert loops >= 2
    for cell in maze.all_cells():
        if cell.is_pattern or not cell.is_dead_end():
            continue
        # tolerated only if every closed wall faces a "42" cell / border
        for direction in DIRECTIONS:
            other = maze.neighbour(cell, direction)
            if cell.has_wall(direction) and other is not None:
                assert other.is_pattern
    # no fully open 3x3 area
    for y in range(maze.height - 2):
        for x in range(maze.width - 2):
            assert not maze.is_open_block(x, y)


def test_seed_is_reproducible() -> None:
    first = MazeGenerator(12, 9, (0, 0), (11, 8), seed=99).generate()
    second = MazeGenerator(12, 9, (0, 0), (11, 8), seed=99).generate()
    third = MazeGenerator(12, 9, (0, 0), (11, 8), seed=100).generate()
    assert first.to_hex_rows() == second.to_hex_rows()
    assert first.to_hex_rows() != third.to_hex_rows()


def test_path_leads_from_entry_to_exit() -> None:
    gen = MazeGenerator(15, 10, (2, 3), (12, 8), perfect=True, seed=3)
    maze = gen.generate()
    x, y = 2, 3
    for move in gen.path:
        cell = maze.get_cell(x, y)
        assert not cell.has_wall(move)
        dx, dy = DIRECTIONS[move]
        x, y = x + dx, y + dy
    assert (x, y) == (12, 8)


def test_small_maze_without_pattern() -> None:
    gen = MazeGenerator(3, 3, (0, 0), (2, 2), seed=0)
    maze = gen.generate()
    assert not gen.has_pattern
    assert maze.pattern_cells == []
    assert reachable_count(maze, maze.get_cell(0, 0)) == 9


@pytest.mark.parametrize("args", [
    (0, 5, (0, 0), (1, 1)),
    (1, 1, (0, 0), (0, 0)),
    (5, 5, (0, 0), (5, 5)),
    (5, 5, (-1, 0), (1, 1)),
    (5, 5, (2, 2), (2, 2)),
])
def test_invalid_parameters(args: tuple[int, int, tuple[int, int],
                                        tuple[int, int]]) -> None:
    with pytest.raises(ValueError):
        MazeGenerator(*args)


def test_entry_on_pattern_is_rejected() -> None:
    gen = MazeGenerator(20, 15, (7, 5), (0, 0), seed=1)
    with pytest.raises(ValueError):
        gen.generate()
