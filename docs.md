## OUTSTANDING:
- Update validity when we figure out how small the maze is allowed to be to include the 42 inside. 
- Is sys.exit() the correct way to end a program, or should we always be raising an Exception?

## General goal
- Take config.txt from the command line; 
- Take the values from it, and put it into a raw string dictionary;
- Check the values for:
    - a) if they exist (no empty values allowed)
    - b) validity
- Validity:
    - WIDTH can't be less than 0;
    - HEIGHT can't be less than 0;
    - ENTRY must be a valid coordinate (i.e X + Y); must be not less than 0; and must be not greater than maze boundaries.
    - same with EXIT.
    - PERFECT can only be "True" or "False". 
    - SEED must be a number greater than 0. 

## Code Walkthrough

### First version

- My original version was rather unsophisticated and tried to do too much at once. It took the config.txt, and then as it ran through it line by line, at the same time tried to check for both that it was not empty, AND for validity. This resulted in a big "elif" chain matching the .txt names; e.g. "elif i == "WIDTH"". 
- The issue with this is that some of the parameters depend on the others for their validity check - ENTRY and EXIT depend on WIDTH and HEIGHT to be valid, and this meant that if for some reason the config.txt had them before WIDTH and HEIGHT, it would crash.
- Other minor errors:
    - Using a list instead of a tuple for the coordinates, since they should be immutable.
    - Using a complicated zip() to stitch the keys and values together instead of just looking up items with .items(), .values(), .keys(), .get()
    - Logic for checking ENTRY and EXIT and WIDTH and HEIGHT was basically identical, suggesting that a helper function would be better
    - I was checking the X coord against both HEIGHT and WIDTH, same with Y coord
    - I never returned a value;
    - I never closed the file. 

### Second version

#### TypedDict

- The first obvious change is the use of a TypedDict. 
- This is a module you can import from typing, that lets you specify exactly the types of certain keys in a dictionary, so that a typechecker can check that this is all proper; otherwise, there's no way for it to know what should be in the Key-Value pairs.
- This is also useful for error-checking, since it will say if a value is of an unexpected type in one of the keys, as well as if we misspell anything later on. 
- ConfigDict is the name of the TypedDict.
    - Width, Height, and Seed are all ints.
    - Entry and Exit are tuples containing ints.
    - Output_File is a string.
    - Perfect is a bool.
- This typechecking only runs where you say that a function is returning a ConfigDict, or typehinting a dict as a ConfigDict.

#### Raw string dictionary

- default value for file_path, in case the name is different or not provided; returns a dictionary containing two strings for Keys and Values.
- First we open the file in read-only mode;
- We then create an empty string_dict;
- We go through the file (object) line by line, and create a line using dictionary comprehension where we split the "WIDTH=16" into two pieces, and then also strip out whitespace from the rightmost part.
- We update the string_dict until we're done.

#### Validation and Conversion

- We take our string_dict from earlier, validate and convert what's in it, and then put it into a final dictionary.
- First we check for empty values in both the Keys and Values.
    - all() returns True if all the values are filled; if even one is '', then it returnsfalse. 
    - So then we check if all() returns False ("if it is True that all() is False"), and if it is, then we quit the program.
- We then create a dictionary called dict_types.
    - it is typehinted as a dictionary that has two types: a string Key, and a "Callable" (i.e. can and will be called on a value) that takes a string (from our string dictionary) as input, and outputs it in various types (hence Any). I could also use a union of different types but this seems a bit overkill.
    - This is pretty fascinating - apparently, in Python you can create a dictionary where the Values are just variable types. Since these types are callable - i.e, you can say int("10") or str(5) - this then allows you to get those Values and call them directly on the value you want to convert, thus ensuring that every value would be converted only to what it should be.
    - Even more fascinating, you can just put in function names, and when the Value is accessed, it will then run the function on what you choose as an input.
        - note that when putting them in the dict, you can't use brackets (e.g parse_coords() or int()) because this means you're calling it in that moment. 
    - So here we send WIDTH, HEIGHT, and SEED all to the same function - parse_height_width_seed - which first casts the value to n, which if it fails will raise a ValueError, and then checks if n is <= 0, in which case it raises another ValueError.
    - We send ENTRY, EXIT to parse_coord, which splits it into two parts and checks that the split actually happened properly, and if so, then returns a tuple of two ints.
    - We don't do anything for OUTPUT_FILE beyond having "str". 
        - I could perhaps make a helper function to check for .txt and accept that only, but I thought it was a bit pointless due to all the false and invalid value checks already existing.
    - PERFECT goes to parse_perfect, which simply hardchecks if the value is True/true or False/false and returns it, raising a ValueError if it's neither.
- We then create an empty converted_dict, which will be our final dict.
- Here we use a loop to go through each Key-Value pair in our string dictionary, assigning them to key and value;
- We then create the Key in the converted_dict and assign its value to "dict_types[key](value).
    - What's happening here? Let's assume we have "WIDTH": "16" as our first pair.
    - So 1) apparently you can just create a Key Value pair by taking an empty dictionary and saying empty_dict[key] = value. 
    - 2) dict_type[key] goes there, finds the Key "WIDTH", and returns its value. Since the value here is a function, it calls the function on the (value) ("16"), which converts it to an int and checks if <= 0. If this passes, and the function returns an int, this is then assigned to the Value slot of the "WIDTH" key in converted_dict.
- This continues throughout, converting to the correct types and checking validation. 
- However, we DON'T check ENTRY, EXIT, since their validation depends on HEIGHT and WIDTH. So we only do this after the loop ends. 
- if everything is okay, we return the converted_dict, explicitly casting it to ConfigDict for the typechecker to check.

### Seed generation

- We initially planned for the seed generation to be here, but after further research I think what we should do is take the SEED value in amazeing.py and put it into random.seed().
