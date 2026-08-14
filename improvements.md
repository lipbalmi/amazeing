- Hardcoded "config.txt" - what if i want it to parse a different file? How can I make it so that no matter what, the file path is always correct?
- Can use default values - so first take filename as parameter (sys.argv[1] if given), and if no filename given then config.txt

DONE

- Should I be using something else than a list for the coordinates, seeing as I don't want them to ever change? i.e. tuple
- Apparently I also fucked up the typing hints for the list, check here https://docs.python.org/3/library/typing.html for how to type a fixed pair vs generic

TO BE DONE

- Separate reading from validation
    - Right now I read and validate in the same moment, but if my file is written any differently (ENTRY OR EXIT before WIDTH or HEIGHT) it will break. 
    - So I should split the code into 2 steps:
        - 1) read the file and make a plain dictionary of raw string key-value pairs
        - 2) Extract and validate values from that dictionary in a deliberate order (dimensions, coordinates)

TO BE DONE

- Use dict method .items() to yield key-value pairs, instead of zip()
- You don't need to loop over every key using if/elif - you can look up keys by name (or use a method like .get()) to get specific values

TO BE DONE

- Don't Repeat Yourself - the logic for checking ENTRY/EXIT is almost identical, same with WIDTH/HEIGHT.
- Use helper functions for repeated validation patterns
- e.g. take a coordinate string, split it, convert it to integers, check it against min/max bounds, return a tuple or list

- A better way to check if something is only true/false is to check "membership inside a collection" e.g. checking if string exists inside of set, or list of allowed values like ["true", "false"]

- In ENTRY/EXIT coordinate checks, I am currently checking X coord against both height & width, and Y coord against both height and width - should only be checking against each other

- Apparently something is wrong with my PERFECT check - why? "not j == "true" or j == "False"" doesn't work due to operator precedence - "not" binds tighter than or. 
- What does this mean?
- trace by hand why this doesn't work. (see also Claude's questions)

- I never return a value.
DONE
- I never close the file.
DONE



## Resources

- https://docs.python.org/3/library/configparser.html
- https://www.google.com/search?q=https://docs.python.org/3/library/stdtypes.html%23mapping-types-dict
- https://realpython.com/python-refactoring/
- 
