# Algorithms for maze generation!

## Thoughts and Questions
- It seems like every algorithm starts with every wall filled in, and removes as necessary.
- It seems like we'll need a way to track if a cell has been visited.
- How do we choose which cell is visited next? Using a random number generator between 1 and 4?
- How does it work with making it a generator class?
- We'll have to think about complexity!
- What even is a maze? How do these algorithms create a maze by removing walls and adding cells to their sets?
- Perfect maze
    - "Spanning tressof the grid graph where every cell is reachable and there are no loops"
    - "This means exactly one path between any two cells"
    - "To create mazes with multiple solutions, you can remove a few random walls after generation, creating loops that add ambiguity"
- Perhaps a good first step is to make a bunch of mazes myself by hand, using each different algorithm to figure out how they work?
- Concepts:
    - spanning trees, trees; simple path; path vs exploration; simple connection; perfectmazes, braided mazes; connected graph; general Graph Theory

## Resources

- https://www.youtube.com/watch?v=sVcB8vUFlmU
    - Depth-First Search
        - Choose a starting point in the field; randomly choose a wall and carve a passage through to the adjacent cell ONLY if the adjacent cell hasn't been visited yet.
        - Update this cell to "current cell". 
        - If all adjacent cells have been visited, back up to the last cell with uncarved walls and repeat.
        - Algorithm ends when process has backed all the way up to the starting point.

    - Prim's Algorithm? Randomised Prim's Algorithm? Any difference or just name?
        - Start with grid full of walls
        - Pick a cell, mark it as part of the maze
        - Add walls of cell neighbour that haven't been visited yet to the wall list
        - While there are walls in the list, pick a random wall;
        - If only one of the two cells that the wall divides is visited, then make the wall a passage and mark the unvisited cell as part of the maze and add the neighbouring walls of the cell to the list
        - remove the wall from the list-
        - ?????

    - Eller's
    - Hunt-and-kill
    - Binary Tree
    - Kruskal's
    - Sidewinder
    - Aldous-Border

- https://lumitree.art/blog/maze-generation
- Depth-First
    - Tends to create long, winding corridors with few short ends, since it goes as long as it can. 
    - Is this true? Isn't the choice of next cell random? Or is there a directional component?

- Kruskal's
- "Start with every cell as its own isolated set. Randomly pick walls and remove them if the cells on either side belong to different sets."
- Produces many short dead ends and a branchy organic look like a coral reef.

- Prim's
- Grows maze outward from starting cell, like a crystal
- Maintains a frontier of walls adjacet to visited region
- Picks a random frontier wall and if it connects to an unvisited cell, removes it and adds the new cell's walls to the frontier

Eller's
- goes one row at a time, using only current and previous row in memory
- O(1)
- Each cell belongs to a set and algorithm randomly merges sets within a row, then extends sets downward to the next row while ensuring connectivity
- Balanced visual character, neither winding nor branchy

- Recursive division
- Starts top-down - empty room and recursively adds walls with single cell pasages
- Bisect space horizontal or vertical, leave a gap, recursive on the two halves
- ????
- Rectilinear look - long straight walls that reveal fractal subdivision structure

- Wilson's
- Perfectly uniform.



- https://professor-l.github.io/mazes/

- https://www.youtube.com/watch?v=jZQ31-4_8KM&list=WL&index=11

- https://www.youtube.com/watch?v=uctN47p_KVk&list=WL&index=10

- https://www.youtube.com/watch?v=HyK_Q5rrcr4&list=WL&index=8

- https://www.youtube.com/watch?v=rop0W4QDOUI&list=WL&index=7

- https://www.youtube.com/watch?v=22Dpi5e9uz8&list=WL&index=6&t=130s

- https://www.youtube.com/watch?v=Y37-gB83HKE&list=WL&index=4

- https://www.astrolog.org/labyrnth/algrithm.htm

- https://web.archive.org/web/20260804161910/https://www.jamisbuck.org/mazes/

- The book Mazes for Programmers, downloaded :)
