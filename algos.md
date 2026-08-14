# Algorithms for maze generation!

## Thoughts and Questions
- It seems like every algorithm starts with every wall filled in, and removes as necessary.
- It seems like we'll need a way to track if a cell has been visited.
- How do we choose which cell is visited next? Using a random number generator between 1 and 4?
- How does it work with making it a generator class?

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

- https://professor-l.github.io/mazes/

- https://www.youtube.com/watch?v=jZQ31-4_8KM&list=WL&index=11

- https://www.youtube.com/watch?v=uctN47p_KVk&list=WL&index=10

- https://www.youtube.com/watch?v=HyK_Q5rrcr4&list=WL&index=8

- https://www.youtube.com/watch?v=rop0W4QDOUI&list=WL&index=7

- https://www.youtube.com/watch?v=22Dpi5e9uz8&list=WL&index=6&t=130s

- https://www.youtube.com/watch?v=Y37-gB83HKE&list=WL&index=4
