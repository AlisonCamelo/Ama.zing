"""mazegen: reusable maze generator (42 A-Maze-ing project).

Create a maze, build it, and read its structure and a solution::

    from mazegen import MazeGenerator

    maze = MazeGenerator(20, 15, seed=42)   # width, height, optional seed
    maze.generate_perfect()                 # perfect maze: one single path
    maze.braid()                            # optional: Pac-Man board (loops)

    maze.grid                    # grid[y][x], 0-15: closed walls as bits
                                 # (N=1, E=2, S=4, W=8; 1 = closed)
    maze.pattern_42              # set of (x, y) cells of the closed "42"
    maze.to_hex_lines()          # rows in hexadecimal, as in the output file
    maze.solve((0, 0), (19, 14))  # shortest path as letters, e.g. "EESSWN"

Custom parameters:

- ``width`` and ``height``: size of the maze in cells.
- ``seed``: the same seed always gives the same maze; ``None`` gives a
  random one.
- ``generate_perfect(start_x, start_y)``: cell where the generation starts
  (default ``(0, 0)``).

The "42" is placed automatically when the maze is at least 9x7 cells;
``pattern_42`` is empty when it does not fit.
"""

from .maze_generator import MazeGenerator

__all__ = ["MazeGenerator"]
