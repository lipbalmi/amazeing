# amazeing - no, YOU'RE amazeing

## General Timeline

1) Repo creation (for Thalia)
	1) git checkout
	2) to sync before pull request: git checkout main, git pull origin main, git checkout branchname, git merge main
	3) Learn rebasing
2) Program taking config.txt arg and handling errors
	1) sys.argv
	2) Errors - use 
		1) invalid config
		2) file not found
		3) bad syntax
		4) impossible maze params
3) Config file + seed
	1) Dictionary - key value pairs
		1) **width** of maze
		2) **height** of maze
		3) **entry** coordinates
		4) **exit** coordinates
		5) **output filename**
		6) **perfect** or **not-perfect**
	2) Default config file
	3) Seed generation
4) Maze
	1) Algorithm (what for?)
	2) **Validity**
		1) Entry and exit **exist** and **are different** and **inside the maze bounds**
		2) **no isolated cells** except the **42 pattern**
		3) **walls at external borders**
		4) **coherent** - neighbouring cells need to have the same walls
	3) Other features:
		1) 
5) Output
6) Graphical interface
7) 
8) Makefile, flake8, mypy, venv, test programs

We can do this!

## Tutorials

https://github.com/r3dBust3r/42-a-maze-ing
https://github.com/Azeroual0101/Amazeing
https://github.com/c3c4d4/amazeing
https://github.com/lscarpul/amazeing

