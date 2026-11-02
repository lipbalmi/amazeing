"""The Maze class: a rectangular grid of Cell objects."""

from typing import Optional

from mazegen.cell import Cell

# (dx, dy) offset to reach the neighbour on each side.
DIRECTIONS: dict[str, tuple[int, int]] = {
    "N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0),
}
# The same wall seen from the neighbouring cell.
OPPOSITE: dict[str, str] = {"N": "S", "E": "W", "S": "N", "W": "E"}

# The "42" drawn with fully closed cells ('#'). The middle column (index 3)
# is a corridor, so the exact centre of the pattern stays open.
PATTERN_42: list[str] = [
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
]
PATTERN_WIDTH = len(PATTERN_42[0])
PATTERN_HEIGHT = len(PATTERN_42)
# Free cells required around the pattern so every corridor stays reachable.
PATTERN_MARGIN = 1


class Maze:
    """A grid of cells plus helper methods to walk and carve it.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        grid: ``grid[y][x]`` is the Cell at column x and row y.
        pattern_cells: The fully closed cells that draw the "42".
    """

    def __init__(self, width: int, height: int) -> None:
        """Create a maze where every cell still has its four walls."""
        self.width = width
        self.height = height
        self.grid: list[list[Cell]] = []
        for y in range(height):
            row: list[Cell] = []
            for x in range(width):
                row.append(Cell(x, y))
            self.grid.append(row)
        self.pattern_cells: list[Cell] = []

    # ---- basic access ---------------------------------------------------
    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside the grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def get_cell(self, x: int, y: int) -> Cell:
        """Return the cell at column x and row y."""
        return self.grid[y][x]

    def all_cells(self) -> list[Cell]:
        """Return every cell in a flat list (row by row)."""
        cells: list[Cell] = []
        for row in self.grid:
            cells.extend(row)
        return cells

    def neighbour(self, cell: Cell, direction: str) -> Optional[Cell]:
        """Return the cell next to ``cell`` on that side, or None."""
        dx, dy = DIRECTIONS[direction]
        nx, ny = cell.x + dx, cell.y + dy
        if not self.in_bounds(nx, ny):
            return None
        return self.get_cell(nx, ny)

    # ---- carving --------------------------------------------------------
    def open_passage(self, cell: Cell, direction: str) -> None:
        """Remove the wall between ``cell`` and its neighbour.

        The wall is removed on both cells so the data stays coherent.
        """
        other = self.neighbour(cell, direction)
        if other is None:
            return
        cell.open_wall(direction)
        other.open_wall(OPPOSITE[direction])

    def close_passage(self, cell: Cell, direction: str) -> None:
        """Put back the wall between ``cell`` and its neighbour."""
        other = self.neighbour(cell, direction)
        if other is None:
            return
        cell.close_wall(direction)
        other.close_wall(OPPOSITE[direction])

    def unvisited_neighbours(self, cell: Cell) -> list[tuple[str, Cell]]:
        """Return (direction, cell) pairs for not yet visited neighbours."""
        result: list[tuple[str, Cell]] = []
        for direction in DIRECTIONS:
            other = self.neighbour(cell, direction)
            if other is not None and not other.visited:
                result.append((direction, other))
        return result

    def open_neighbours(self, cell: Cell) -> list[tuple[str, Cell]]:
        """Return (direction, cell) pairs reachable through an open wall."""
        result: list[tuple[str, Cell]] = []
        for direction in DIRECTIONS:
            other = self.neighbour(cell, direction)
            if other is not None and not cell.has_wall(direction):
                result.append((direction, other))
        return result

    # ---- the "42" pattern ----------------------------------------------
    def can_hold_pattern(self) -> bool:
        """Return True if the grid is big enough for the "42" pattern."""
        needed_width = PATTERN_WIDTH + 2 * PATTERN_MARGIN
        needed_height = PATTERN_HEIGHT + 2 * PATTERN_MARGIN
        return self.width >= needed_width and self.height >= needed_height

    def place_42_pattern(self) -> None:
        """Mark the cells drawing the "42" in the middle of the grid.

        Pattern cells are flagged ``is_pattern`` and ``visited`` so the
        generator never carves into them: they keep their four walls.
        """
        left = self.width // 2 - PATTERN_WIDTH // 2
        top = self.height // 2 - PATTERN_HEIGHT // 2
        for row_index, row in enumerate(PATTERN_42):
            for col_index, char in enumerate(row):
                if char == "#":
                    cell = self.get_cell(left + col_index, top + row_index)
                    cell.is_pattern = True
                    cell.visited = True
                    self.pattern_cells.append(cell)

    # ---- open area check --------------------------------------------------
    def is_open_block(self, x0: int, y0: int) -> bool:
        """Return True if the 3x3 block with top-left (x0, y0) is fully open.

        "Fully open" means every wall between two cells of the block is
        removed, which the subject forbids (corridors max. 2 cells wide).
        """
        if not self.in_bounds(x0, y0) or not self.in_bounds(x0 + 2, y0 + 2):
            return False
        for y in range(y0, y0 + 3):
            for x in range(x0, x0 + 3):
                cell = self.get_cell(x, y)
                if x < x0 + 2 and cell.has_wall("E"):
                    return False
                if y < y0 + 2 and cell.has_wall("S"):
                    return False
        return True

    def creates_open_area(self, cell: Cell) -> bool:
        """Return True if ``cell`` belongs to any fully open 3x3 block."""
        for y0 in range(cell.y - 2, cell.y + 1):
            for x0 in range(cell.x - 2, cell.x + 1):
                if self.is_open_block(x0, y0):
                    return True
        return False

    # ---- export ---------------------------------------------------------
    def to_hex_rows(self) -> list[str]:
        """Return one string per row, one hexadecimal digit per cell."""
        rows: list[str] = []
        for row in self.grid:
            digits = ""
            for cell in row:
                digits += cell.to_hex()
            rows.append(digits)
        return rows
