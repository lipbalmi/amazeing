# amazeing - no, YOU'RE amazeing

## General Timeline

1) Repo creation (for Thalia)
	1) git checkout
	2) to sync before pull request: git checkout main, git pull origin main, git checkout branchname, git merge main
	3) Learn rebasing
~~2) Program taking config.txt arg and handling errors~~
	~~1) sys.argv~~
	~~2) Errors - use~~ 
		~~1) invalid config~~
		~~2) file not found~~
		~~3) bad syntax~~
		4) impossible maze params (42, perfect/not perfect)
~~3) Config file + seed~~
	~~1) Dictionary - key value pairs~~
		~~1) **width** of maze~~
		~~2) **height** of maze~~
		~~3) **entry** coordinates~~
		~~4) **exit** coordinates~~
		~~5) **output filename**~~
		~~6) **perfect** or **not-perfect**~~
	~~2) Default config file~~
	3) Seed generation
4) Maze
	1) After some research, I think that we first of all have to figure out the class structure, as this defines everything else including our implementation of the algorithm. 
		- "Mazes for Programmers" book (written in Ruby but perhaps still useful!)
			- He creates a Grid class, and a Cell class.
			- Pseudocode: The Grid instantiates all the Cells; gets a random Cell to start; iterates over every cell in the grid, doing something to each one; ends.
			- The Grid is the container for the Cells. It instantiates the Cell class as many times as necessary to fill the grid.
			- The Cells keep track of:
				- Where they are (coordinates, based on row and column);
				- Which cells are to their NSEW.
					- self.row, self.column, probably.
				- The constructor comes next:
					- Takes two parameters (row and column of cell) and uses some kind of data structure to track which neighbour cells are joined to this cell.
				- Methods:
					- Linking and unlinking cells; must be bidirectional, since each cell has its own wall;
					- Links - queries all cells connected to this cell
					- Linked? - queries if current cell is linked
					- neighbours - queries list of cells that adjoin the cell and puts them into a list (useful when needing to go in a direction)
			- The Grid class:
				- A wrapper around a 2d array of cells (? Is this the data structure or just a visual metaphor?)
				- Keeps track of number of rows and columns
				- Constructor:
					- Takes dimensions of desired grid and sets it as attributes
					- Initialises grid by calling `prepare_grid` and `configure_cells`
				- Methods:
					- `prepare_grid`: creates an array of rows and columns, populates them with Cell instances
					- `configure_cells`: Puts location of Cells into row and column variables, and then creates NSEW variables for the adjoining Cells
			- Custom function for boundary cases that checks if a movement would take us out of the bounds of the maze
			- A random cell accessing method
			- A size (x times y) method
			- Iterator methods for looping over cells
			- `each_row`: generator that goes through the grid and yields each row one by one
			- `each_cell`: a generator that calls `each_row`, and within the yielded row goes through the row and yields each cell
	2) At the same time, figuring out the output is super important, because otherwise we can't test that anything is working!
		- Ascii output - how easy would it be?
		- Is it using a "bitfield grid", where bits represent walls? 
		- One hex digit per cell.
			- So "A" is 10 in binary, which is 1010, which means North is 0 and open, East is 1 and closed, 2 is South and open, 3 is West and closed.
		- Stored row by row (!), one row per line!
		- After an empty line (i.e. it's finished writing them in) you then insert:
			- Entry coords
			- Exit coords
			- Shortest valid path (!)
				- Do we have to code an algorithm to solve the maze, then?
				- e.g. Dijkstra's Algorithm?
	3) The algorithm - see algos.md in 'algorithm' branch. Here some algorithms are discussed. 
	1) Algorithm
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

