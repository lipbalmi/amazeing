import random
import typing
import sys
from typing import TypedDict


class ConfigDict(TypedDict): #am I checking against the String Dict or the normal dict?
    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int] 
    EXIT: tuple[int, int] 
    OUTPUT_FILE: str
    PERFECT: bool #is it bool?
    SEED: int

def make_dict(file_path: str = "config.txt") -> dict[str, str]: 
    file_object: typing.TextIO = open(file_path, "r")
    string_dict: dict[str, str] = {}
    for line in file_object:
        new_line = {line.split("=")[0]: line.split("=")[1].rstrip()}
        string_dict.update(new_line)
    file_object.close()
    return string_dict

# .values() - Returns a view object containing all dict values
# .items() - Returns a view object containing all key-value pairs as a tuple
# .get() - Returns a value associated with a specific key.
# Since Python's built-in types (int, str, bool) are themselves callable — int("10") works, str(5) works — 
# you can loop through string_dict.items(), look up each key in this table to get which type-function applies
# and call it directly on the value.
# The structure that fits: 
# an ordinary dict mapping each field name to its target type — 
# something like {"WIDTH": int, "HEIGHT": int, "OUTPUT_FILE": str, "PERFECT": bool, ...}

def dict_validation(string_dict: dict[str, str]) -> ConfigDict:
    if not all(string_dict.keys()) or not all(string_dict.values()):
        sys.exit("Empty value detected. Try again!")
    dict_types = {"WIDTH": parse_height_width_seed, "HEIGHT": parse_height_width_seed, "ENTRY": parse_coord, "EXIT": parse_coord, "OUTPUT_FILE": str, "PERFECT": parse_perfect, "SEED": parse_height_width_seed}
    converted_dict = {}
    for key, value in string_dict.items():
        try:
            converted_dict[key] = typing.cast(typing.Callable[..., typing.Any], dict_types[key])(value)
        except ValueError:
            print(f"{key} is invalid")
            sys.exit() 
    v, w = converted_dict["ENTRY"]
    if not (0 <= v < converted_dict["WIDTH"] and 0 <= w < converted_dict["HEIGHT"]):
        sys.exit("ENTRY is out of bounds")
    x, y = converted_dict["EXIT"]
    if not (0 <= x < converted_dict["WIDTH"] and 0 <= y < converted_dict["HEIGHT"]):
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

dict_test = make_dict()
final_dict = dict_validation(dict_test)
print(final_dict)


'''config_keys = config_dict.keys()
    config_values = config_dict.values()
    for i, j in zip(config_keys, config_values):
        if i == '' or j == '':
            print("Key or Value entry is empty. Fix your config file!")
            sys.exit()
        elif i == "WIDTH":
            width: int = int(j)
            if width <= 0:
                print("Width value is invalid.")
                sys.exit()
        elif i == "HEIGHT":
            height: int = int(j)
            if height <= 0:
                print("Height value is invalid.")
                sys.exit()
        elif i == "ENTRY": # How do i check here? Can I convert it to a list, or a tuple?
            entry: list[int, int] = [int(j.split(",")[0]), int(j.split(",")[1])] 
            if entry[0] < 0 or entry[1] < 0:
                print("negative values are not allowed for entry/exit.")
                sys.exit()
            if entry[0] > height or entry[0] > width:
                print("Entry/exit values cannot be greater than maze boundaries.")
                sys.exit()
            if entry[1] > height or entry[1] > width:
                print("Entry/exit values cannot be greater than maze boundaries.")
                sys.exit()
        elif i == "EXIT":
            exit_coord: list[int, int] = [int(j.split(",")[0]), int(j.split(",")[1])] 
            if exit_coord[0] < 0 or exit_coord[1] < 0:
                print("negative values are not allowed for entry/exit.")
                sys.exit()
            if exit_coord[0] > height or exit_coord[0] > width:
                print("Entry/exit values cannot be greater than maze boundaries.")
                sys.exit()
            if exit_coord[1] > height or exit_coord[1] > width:
                print("Entry/exit values cannot be greater than maze boundaries.")
                sys.exit()
            pass
        elif i == "PERFECT":
            if not j == "true" or j == "false":
                print("Only use true/false for Perfect value.")
                sys.exit()
        elif i == "SEED":
            pass

    
dict_make()
'''


#CHECKING VALIDITY

# What is invalid?
# Width can't be <=0; height can't be <=0; entry can't be <0 and not bigger than size of maze
# exit can't be bigger than size of maze or less than 0
# Output_file - not empty
# perfect can only be True or False, nothing else
# none can be empty

#SEED GEN

# Seed gen - "(non-int strings are hashed)" - what does this mean? 
# Learn about procgen and why giving it a seed ensures it's always working.
# can seeds be any number, including negatives? Important when checking validity.
#https://www.youtube.com/watch?v=-POwgollFeY
#https://www.youtube.com/watch?v=-7I9ffz-kHk
