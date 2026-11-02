"""Writing the maze to the output file in the subject's hexadecimal format."""

from mazegen import Maze


def write_maze_file(path: str, maze: Maze, entry: tuple[int, int],
                    exit: tuple[int, int], moves: list[str]) -> None:
    """Write the maze, then an empty line, then entry, exit and the path.

    Args:
        path: Output file name.
        maze: The generated maze.
        entry: (x, y) of the entry.
        exit: (x, y) of the exit.
        moves: Shortest path as a list of N/E/S/W letters.

    Raises:
        OSError: If the file cannot be written.
    """
    with open(path, "w", encoding="utf-8") as file:
        for row in maze.to_hex_rows():
            file.write(row + "\n")
        file.write("\n")
        file.write(f"{entry[0]},{entry[1]}\n")
        file.write(f"{exit[0]},{exit[1]}\n")
        file.write("".join(moves) + "\n")
