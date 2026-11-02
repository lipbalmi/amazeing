"""Terminal (ASCII + ANSI colours) rendering of a maze."""

from mazegen import DIRECTIONS, Maze

RESET = "\033[0m"
BLOCK = "\u2588\u2588"      # two full-block characters = one square
EMPTY = "  "

# (name, ANSI colour code) pairs the user can cycle through for the walls.
WALL_COLOURS: list[tuple[str, str]] = [
    ("white", "\033[97m"),
    ("green", "\033[92m"),
    ("yellow", "\033[93m"),
    ("blue", "\033[94m"),
    ("red", "\033[91m"),
]
PATH_COLOUR = "\033[96m"      # cyan
ENTRY_COLOUR = "\033[95m"     # magenta
EXIT_COLOUR = "\033[91m"      # red
PATTERN_COLOUR = "\033[90m"   # grey


class TerminalDisplay:
    """Draw a maze as coloured blocks in the terminal.

    Every cell becomes a 2x2 area of "squares" plus a shared border, so a
    maze of W x H cells is drawn on a grid of (2W+1) x (2H+1) squares.
    Odd positions are cell centres, even positions are walls or corners.

    Attributes:
        colour_index: Which entry of WALL_COLOURS is currently used.
        show_path: Whether the shortest path is drawn.
    """

    def __init__(self) -> None:
        """Start with white walls and the path visible."""
        self.colour_index = 0
        self.show_path = True

    def rotate_colours(self) -> str:
        """Switch to the next wall colour and return its name."""
        self.colour_index = (self.colour_index + 1) % len(WALL_COLOURS)
        return WALL_COLOURS[self.colour_index][0]

    def toggle_path(self) -> bool:
        """Show or hide the path and return the new state."""
        self.show_path = not self.show_path
        return self.show_path

    def render(self, maze: Maze, entry: tuple[int, int],
               exit: tuple[int, int], moves: list[str]) -> str:
        """Return the maze as a multi-line string ready to print."""
        wall = WALL_COLOURS[self.colour_index][1] + BLOCK + RESET
        rows = 2 * maze.height + 1
        cols = 2 * maze.width + 1
        squares: list[list[str]] = []
        for _ in range(rows):
            squares.append([EMPTY] * cols)

        for cell in maze.all_cells():
            gx, gy = 2 * cell.x + 1, 2 * cell.y + 1
            # The four corners around a cell are always walls.
            squares[gy - 1][gx - 1] = wall
            squares[gy - 1][gx + 1] = wall
            squares[gy + 1][gx - 1] = wall
            squares[gy + 1][gx + 1] = wall
            if cell.has_wall("N"):
                squares[gy - 1][gx] = wall
            if cell.has_wall("S"):
                squares[gy + 1][gx] = wall
            if cell.has_wall("W"):
                squares[gy][gx - 1] = wall
            if cell.has_wall("E"):
                squares[gy][gx + 1] = wall
            if cell.is_pattern:
                squares[gy][gx] = PATTERN_COLOUR + BLOCK + RESET

        if self.show_path:
            self._draw_path(squares, entry, moves)

        ex, ey = entry
        squares[2 * ey + 1][2 * ex + 1] = ENTRY_COLOUR + BLOCK + RESET
        xx, xy = exit
        squares[2 * xy + 1][2 * xx + 1] = EXIT_COLOUR + BLOCK + RESET

        lines: list[str] = []
        for row in squares:
            lines.append("".join(row))
        return "\n".join(lines)

    @staticmethod
    def _draw_path(squares: list[list[str]], entry: tuple[int, int],
                   moves: list[str]) -> None:
        """Colour the cells of the path and the passages between them."""
        mark = PATH_COLOUR + BLOCK + RESET
        x, y = entry
        squares[2 * y + 1][2 * x + 1] = mark
        for move in moves:
            dx, dy = DIRECTIONS[move]
            squares[2 * y + 1 + dy][2 * x + 1 + dx] = mark   # the passage
            x += dx
            y += dy
            squares[2 * y + 1][2 * x + 1] = mark             # the next cell
