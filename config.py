"""Reading and checking the KEY=VALUE configuration file."""

from typing import Optional

REQUIRED_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")


class ConfigError(Exception):
    """Raised when the configuration file is missing or invalid."""


class Config:
    """The maze options read from the configuration file.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: (x, y) of the entry cell.
        exit: (x, y) of the exit cell.
        output_file: Path of the file where the maze is written.
        perfect: True for a perfect maze, False for a Pac-Man board.
        seed: Optional seed for reproducible mazes.
    """

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int], exit: tuple[int, int],
                 output_file: str, perfect: bool,
                 seed: Optional[int] = None) -> None:
        """Store the already parsed values."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.output_file = output_file
        self.perfect = perfect
        self.seed = seed

    @classmethod
    def from_file(cls, path: str) -> "Config":
        """Read and validate a configuration file.

        Lines starting with '#' and empty lines are ignored. Every other
        line must look like ``KEY=VALUE``.

        Raises:
            ConfigError: With a clear message on any problem.
        """
        try:
            with open(path, "r", encoding="utf-8") as file:
                lines = file.readlines()
        except FileNotFoundError:
            raise ConfigError(f"configuration file not found: {path}")
        except OSError as error:
            raise ConfigError(f"cannot read {path}: {error}")
        values = cls._parse_lines(lines)
        for key in REQUIRED_KEYS:
            if key not in values:
                raise ConfigError(f"missing mandatory key: {key}")
        width = cls._parse_int(values, "WIDTH")
        height = cls._parse_int(values, "HEIGHT")
        entry = cls._parse_coordinates(values, "ENTRY")
        exit_ = cls._parse_coordinates(values, "EXIT")
        perfect = cls._parse_bool(values, "PERFECT")
        seed: Optional[int] = None
        if "SEED" in values and values["SEED"] != "":
            seed = cls._parse_int(values, "SEED")
        output_file = values["OUTPUT_FILE"]
        if output_file == "":
            raise ConfigError("OUTPUT_FILE must not be empty")
        return cls(width, height, entry, exit_, output_file, perfect, seed)

    @staticmethod
    def _parse_lines(lines: list[str]) -> dict[str, str]:
        """Turn the file lines into a KEY -> VALUE dictionary."""
        values: dict[str, str] = {}
        for number, raw in enumerate(lines, start=1):
            line = raw.strip()
            if line == "" or line.startswith("#"):
                continue
            if "=" not in line:
                raise ConfigError(
                    f"line {number}: expected KEY=VALUE, got '{line}'")
            key, value = line.split("=", 1)
            key = key.strip().upper()
            if key == "":
                raise ConfigError(f"line {number}: empty key")
            values[key] = value.strip()
        return values

    @staticmethod
    def _parse_int(values: dict[str, str], key: str) -> int:
        """Return the value of ``key`` as a positive integer."""
        try:
            number = int(values[key])
        except ValueError:
            raise ConfigError(f"{key} must be an integer, got '{values[key]}'")
        if key in ("WIDTH", "HEIGHT") and number < 1:
            raise ConfigError(f"{key} must be at least 1, got {number}")
        return number

    @staticmethod
    def _parse_coordinates(values: dict[str, str],
                           key: str) -> tuple[int, int]:
        """Return the value of ``key`` as an (x, y) tuple."""
        parts = values[key].split(",")
        if len(parts) != 2:
            raise ConfigError(f"{key} must look like x,y, got '{values[key]}'")
        try:
            x = int(parts[0].strip())
            y = int(parts[1].strip())
        except ValueError:
            raise ConfigError(f"{key} must contain two integers, "
                              f"got '{values[key]}'")
        return (x, y)

    @staticmethod
    def _parse_bool(values: dict[str, str], key: str) -> bool:
        """Return the value of ``key`` as a boolean (True/False)."""
        text = values[key].lower()
        if text == "true":
            return True
        if text == "false":
            return False
        raise ConfigError(f"{key} must be True or False, got '{values[key]}'")
