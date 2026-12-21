"""Tests del generador de laberintos (mazegen)."""

from mazegen.maze_generator import MOVES, MazeGenerator


def test_paredes_coherentes() -> None:
    """Cada pared compartida está igual en las dos celdas vecinas."""
    maze = MazeGenerator(20, 15, seed=42)
    maze.generate_perfect()
    for y in range(maze.height):
        for x in range(maze.width):
            for direction, (dx, dy, opposite) in MOVES.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < maze.width and 0 <= ny < maze.height:
                    mia = bool(maze.grid[y][x] & direction)
                    vecina = bool(maze.grid[ny][nx] & opposite)
                    assert mia == vecina


def test_misma_semilla() -> None:
    """Con la misma semilla sale el mismo laberinto."""
    maze_a = MazeGenerator(20, 15, seed=42)
    maze_a.generate_perfect()
    maze_b = MazeGenerator(20, 15, seed=42)
    maze_b.generate_perfect()
    assert maze_a.grid == maze_b.grid


def test_42_cerrado() -> None:
    """Las celdas del '42' tienen las 4 paredes cerradas."""
    maze = MazeGenerator(20, 15, seed=42)
    maze.generate_perfect()
    assert len(maze.pattern_42) > 0
    for x, y in maze.pattern_42:
        assert maze.grid[y][x] == 15
