#!/bin/python3

import sys

arg_total: int = len(sys.argv)
if arg_total > 1:
    try:
        with open(sys.argv[1], 'rt') as f:
            print(f.read())
    except OSError:
        print(f"Could not open/read {sys.argv[1]}!")
        sys.exit()
else:
    print("No arguments/files provided.")
    sys.exit()
