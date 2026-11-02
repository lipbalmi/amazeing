"""Shortest path search (Breadth-First Search, iterative with a deque)."""

from collections import deque
from typing import Optional

from mazegen.cell import Cell
from mazegen.maze import Maze


def find_shortest_path(maze: Maze, start: Cell, goal: Cell) -> list[str]:
    """Return the shortest list of moves (N/E/S/W) from start to goal.

    BFS explores the maze layer by layer: all cells at distance 1, then
    distance 2, and so on. The first time the goal is reached we are sure
    it was through a shortest path. ``came_from`` remembers, for every
    reached cell, which cell we came from and in which direction; walking
    this chain backwards from the goal rebuilds the path.

    Args:
        maze: The maze to search in.
        start: The entry cell.
        goal: The exit cell.

    Returns:
        The moves as letters, e.g. ``["E", "E", "S"]``. Empty if the goal
        cannot be reached.
    """
    queue: deque[Cell] = deque([start])
    came_from: dict[Cell, Optional[tuple[Cell, str]]] = {start: None}

    while queue:
        current = queue.popleft()
        if current is goal:
            break
        for direction, neighbour in maze.open_neighbours(current):
            if neighbour not in came_from:
                came_from[neighbour] = (current, direction)
                queue.append(neighbour)

    if goal not in came_from:
        return []

    # Walk back from the goal to the start, then reverse the moves.
    moves: list[str] = []
    cell = goal
    while cell is not start:
        previous = came_from[cell]
        if previous is None:
            break
        cell, direction = previous
        moves.append(direction)
    moves.reverse()
    return moves
