import typing
import sys
from typing import TypedDict
from typing import Callable
from typing import Any


class ConfigDict(TypedDict):
    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str
    PERFECT: bool
    SEED: int


def make_dict(file_path: str = "config.txt") -> dict[str, str]:
    file_object: typing.TextIO = open(file_path, "r")
    string_dict: dict[str, str] = {}
    for line in file_object:
        new_line = {line.split("=")[0]: line.split("=")[1].rstrip()}
        string_dict.update(new_line)
    file_object.close()
    return string_dict


def dict_validation(string_dict: dict[str, str]) -> ConfigDict:
    if not all(string_dict.keys()) or not all(string_dict.values()):
        sys.exit("Empty value detected. Try again!")
    dict_types: dict[str, Callable[[str], Any]] = {
        "WIDTH": parse_height_width_seed,
        "HEIGHT": parse_height_width_seed,
        "ENTRY": parse_coord,
        "EXIT": parse_coord,
        "OUTPUT_FILE": str,
        "PERFECT": parse_perfect,
        "SEED": parse_height_width_seed
    }
    converted_dict = {}
    for key, value in string_dict.items():
        try:
            converted_dict[key] = dict_types[key](value)
        except ValueError:
            print(f"{key} is invalid")
            sys.exit()
    v, w = converted_dict["ENTRY"]
    if not (0 <= v < converted_dict["WIDTH"] and
            0 <= w < converted_dict["HEIGHT"]):
        sys.exit("ENTRY is out of bounds")
    x, y = converted_dict["EXIT"]
    if not (0 <= x < converted_dict["WIDTH"] and
            0 <= y < converted_dict["HEIGHT"]):
        sys.exit("EXIT is out of bounds.")
    return typing.cast(ConfigDict, converted_dict)


def parse_height_width_seed(value: str) -> int:
    n = int(value)
    if n <= 0:
        raise ValueError("HEIGHT must be greater than 0")
    return n


def parse_coord(value: str) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"expected two coordinates, got {value}")
    return int(parts[0]), int(parts[1])


def parse_perfect(perfect: str) -> bool:
    p = perfect
    if p == "true" or p == "True":
        return True
    elif p == "false" or p == "False":
        return False
    else:
        raise ValueError("PERFECT must be either true or false.")
