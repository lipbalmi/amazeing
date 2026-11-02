"""The Cell class: one square of the maze and its four walls."""

# Bit used for each wall in the hexadecimal output format (see subject):
# bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West.
WALL_BITS: dict[str, int] = {"N": 1, "E": 2, "S": 4, "W": 8}


class Cell:
    """One square of the maze grid.

    Attributes:
        x: Column index (0 is the left-most column).
        y: Row index (0 is the top row).
        walls: One flag per side ("N", "E", "S", "W"). True means the wall
            is closed, False means there is a passage.
        visited: Used by the generator to remember already carved cells.
        is_pattern: True when the cell is part of the "42" pattern. Such a
            cell keeps its four walls closed and is never carved.
    """

    def __init__(self, x: int, y: int) -> None:
        """Create a cell with all four walls closed."""
        self.x = x
        self.y = y
        self.walls: dict[str, bool] = {
            "N": True, "E": True, "S": True, "W": True,
        }
        self.visited = False
        self.is_pattern = False

    def has_wall(self, direction: str) -> bool:
        """Return True if the wall on this side is closed."""
        return self.walls[direction]

    def open_wall(self, direction: str) -> None:
        """Remove the wall on this side (create a passage)."""
        self.walls[direction] = False

    def close_wall(self, direction: str) -> None:
        """Put the wall back on this side."""
        self.walls[direction] = True

    def open_directions(self) -> list[str]:
        """Return the list of sides that have no wall."""
        result: list[str] = []
        for direction, closed in self.walls.items():
            if not closed:
                result.append(direction)
        return result

    def is_dead_end(self) -> bool:
        """Return True if the cell has exactly one opening."""
        return len(self.open_directions()) == 1

    def to_hex(self) -> str:
        """Encode the closed walls as one hexadecimal digit.

        Each closed wall sets its bit (N=1, E=2, S=4, W=8). For example a
        cell with only the north and east walls closed gives 1 + 2 = 3.

        Returns:
            A single character in "0123456789abcdef".
        """
        value = 0
        for direction, bit in WALL_BITS.items():
            if self.walls[direction]:
                value = value | bit
        return format(value, "x")

    def __repr__(self) -> str:
        """Short text used when printing a cell while debugging."""
        return f"Cell({self.x}, {self.y}, walls={self.to_hex()})"
