"""A-Maze-ing: generate a maze from a config file, save it and show it.

Usage::

    python3 a_maze_ing.py config.txt
"""

import sys
from typing import Optional

from config import Config, ConfigError
from display import TerminalDisplay
from mazegen import MazeGenerator
from output import write_maze_file

MENU = (
    "\n=== A-Maze-ing ===\n"
    "1. Re-generate a new maze\n"
    "2. Show / Hide the shortest path\n"
    "3. Rotate the wall colours\n"
    "4. Quit"
)


class App:
    """The interactive program: holds the config, the maze and the display.

    Attributes:
        config: Options read from the configuration file.
        display: The terminal renderer (colours, show/hide path).
        seed: Seed used for the current maze (None = random).
        generator: The MazeGenerator of the current maze.
    """

    def __init__(self, config: Config) -> None:
        """Generate the first maze and write it to the output file."""
        self.config = config
        self.display = TerminalDisplay()
        self.seed: Optional[int] = config.seed
        self.generator = self._build_generator()

    def _build_generator(self) -> MazeGenerator:
        """Create a generator, run it and save the result to the file."""
        generator = MazeGenerator(
            self.config.width, self.config.height,
            self.config.entry, self.config.exit,
            perfect=self.config.perfect, seed=self.seed,
        )
        generator.generate()
        if not generator.has_pattern:
            print("Error: the maze is too small for the '42' pattern "
                  "(needs at least 9x7 cells), pattern omitted.")
        write_maze_file(self.config.output_file, generator.maze,
                        self.config.entry, self.config.exit, generator.path)
        return generator

    def regenerate(self) -> None:
        """Build a new maze. With a seed we simply use seed + 1."""
        if self.seed is not None:
            self.seed += 1
        self.generator = self._build_generator()

    def show(self) -> None:
        """Print the maze, some information and the menu."""
        print(self.display.render(self.generator.maze, self.config.entry,
                                  self.config.exit, self.generator.path))
        mode = "perfect" if self.config.perfect else "pac-man (loops)"
        seed_text = "random" if self.seed is None else str(self.seed)
        print(f"Size {self.config.width}x{self.config.height} | mode: {mode}"
              f" | seed: {seed_text} | path length: "
              f"{len(self.generator.path)} | saved to "
              f"{self.config.output_file}")
        print(MENU)

    def run(self) -> int:
        """Menu loop. Returns the process exit code."""
        while True:
            self.show()
            try:
                choice = input("Choice? (1-4): ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            if choice == "1":
                try:
                    self.regenerate()
                except (ValueError, OSError) as error:
                    print(f"Error: {error}")
                    return 1
            elif choice == "2":
                self.display.toggle_path()
            elif choice == "3":
                name = self.display.rotate_colours()
                print(f"Wall colour: {name}")
            elif choice == "4":
                return 0
            else:
                print("Please enter a number between 1 and 4.")


def main(argv: list[str]) -> int:
    """Program entry point. Returns the process exit code."""
    if len(argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        return 1
    try:
        config = Config.from_file(argv[1])
        app = App(config)
    except ConfigError as error:
        print(f"Error: invalid configuration: {error}")
        return 1
    except ValueError as error:
        print(f"Error: impossible maze parameters: {error}")
        return 1
    except OSError as error:
        print(f"Error: cannot write the output file: {error}")
        return 1
    return app.run()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
