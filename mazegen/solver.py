"""Shortest path search (Breadth-First Search, iterative with a deque)."""

from collections import deque
from typing import Optional

from mazegen.cell import Cell
from mazegen.maze import Maze


def find_shortest_path(maze: Maze, start: Cell, goal: Cell) -> list[str]:
    """Return the shortest list of moves (N/E/S/W) from start to goal.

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
