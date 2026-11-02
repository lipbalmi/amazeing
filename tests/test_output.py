"""Tests for the output file: format and verdict of maze_analyzer.py."""

from pathlib import Path

import pytest

import maze_analyzer
from display import TerminalDisplay
from mazegen import MazeGenerator
from output import write_maze_file


def generate_file(tmp_path: Path, perfect: bool) -> str:
    """Generate a 20x15 maze and write it to a temporary file."""
    gen = MazeGenerator(20, 15, (0, 0), (19, 14), perfect=perfect, seed=11)
    gen.generate()
    path = str(tmp_path / "maze.txt")
    write_maze_file(path, gen.maze, (0, 0), (19, 14), gen.path)
    return path


def test_file_format(tmp_path: Path) -> None:
    path = generate_file(tmp_path, perfect=True)
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    assert lines[-1] == ""                    # file ends with '\n'
    assert len(lines[0]) == 20
    assert lines[15] == ""                    # empty separator line
    assert lines[16] == "0,0"
    assert lines[17] == "19,14"
    assert set(lines[18]) <= set("NESW")
    for row in lines[:15]:
        assert set(row) <= set("0123456789abcdef")


@pytest.mark.parametrize("perfect, expected", [
    (True, "PERFECT maze"),
    (False, "Pac-Man-USABLE"),
])
def test_analyzer_verdict(tmp_path: Path, perfect: bool,
                          expected: str) -> None:
    path = generate_file(tmp_path, perfect)
    maze = maze_analyzer.Maze.from_file(path)
    report = maze_analyzer.analyze(maze)
    assert not report.incoherent
    text = maze_analyzer.verdict(report, min_loops=2, max_dead_ends=0)
    assert text.startswith(expected)


def test_display_renders_all_rows() -> None:
    gen = MazeGenerator(6, 4, (0, 0), (5, 3), seed=2)
    gen.generate()
    display = TerminalDisplay()
    text = display.render(gen.maze, (0, 0), (5, 3), gen.path)
    assert len(text.split("\n")) == 2 * 4 + 1
    assert display.rotate_colours() == "green"
    assert display.toggle_path() is False
