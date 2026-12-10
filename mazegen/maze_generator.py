""" Generador de laberintos reutilizable (Paquete mazegen) """

import random
from typing import Dict, List, Optio    nal, Tuple

N, E, S, W = 1, 2, 4, 8

MOVES : Dict[int, Tuple[int, int, int]] = {
    N: (0, -1, S),
    E: (1, 0, W),
    S: (0, 1, N),
    W: (-1, 0, E),
}

class MazeGenerator:
    """Genera laberintos sobre una cuadricula de celdas."""

    def __init__(self, width: int, height: int,
                 seed: Optional[int] = None) -> None:
        """Crea un laberinto con todas las paredes cerradas."""
        self.width = width
        self.height = height
        self.grid: List[List[int]] = [
            [15] * width for _ in range(height)
        ]
        self.rng = random.Random(seed)

    def open_wall(self, x: int, y: int, direction: int) -> None:
        """Abre la pared en 'direction' y la de la vecina (coherencia)."""
        dx, dy, opposite = MOVES[direction]
        self.grid[y][x] &= ~direction
        self.grid[y + dy][x + dx] &= ~opposite

    def _unvisited_neighbors(self, x: int, y: int,
                             visited: List[List[bool]]) -> List[int]:
        """Direcciones hacia vecinas dentro del laberinto y no visitadas."""
        result: List[int] = []
        for direction, (dx, dy, _) in MOVES.items():
            nx, ny = x + dx, y + dy
            inside = 0 <= nx < self.width and 0 <= ny < self.height
            if inside and not visited[ny][nx]:
                result.append(direction)
        return result

    def generate_perfect(self, start_x: int = 0, start_y: int = 0) -> None:
        """Genera un laberinto perfecto con DFS (recursive backtracker)."""
        visited = [[False] * self.width for _ in range(self.height)]
        visited[start_y][start_x] = True
        stack: List[Tuple[int, int]] = [(start_x, start_y)]
        while stack:
            x, y = stack[-1]
            options = self._unvisited_neighbors(x, y, visited)
            if not options:
                stack.pop()
                continue
            direction = self.rng.choice(options)
            dx, dy, _ = MOVES[direction]
            self.open_wall(x, y, direction)
            visited[y + dy][x + dx] = True
            stack.append(x + dx, y + dy)

    def to_hex_lines(self) -> List[str]:
        """Devuelve cada fila del laberinto en hexadecimal"""
        lineas: List[str] = []
        for fila in self.grid:
            letras = []
            for numero in fila:
                letras.append(format(numero, "X"))
            lineas.append("".join(letras))
        return lineas


if __name__ == "__main__":
    maze = MazeGenerator(5, 4, seed=42)
    maze.generate_perfect()
    for linea in maze.to_hex_lines():
        print(linea)