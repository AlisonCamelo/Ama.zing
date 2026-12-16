""" Generador de laberintos reutilizable (Paquete mazegen) """

import random
from typing import Dict, List, Optional, Set, Tuple
from collections import deque

N, E, S, W = 1, 2, 4, 8

MOVES: Dict[int, Tuple[int, int, int]] = {
    N: (0, -1, S),
    E: (1, 0, W),
    S: (0, 1, N),
    W: (-1, 0, E),
}

PATTERN_42: List[Tuple[int, int]] = [
    (0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (2, 3), (2, 4),
    (4, 0), (5, 0), (6, 0), (6, 1), (4, 2), (5, 2), (6, 2), (4, 3),
    (4, 4), (5, 4), (6, 4),
]
PATTERN_W, PATTERN_H = 7, 5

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
        self.pattern_42: Set[Tuple[int, int]] = self._place_pattern()

    def _place_pattern(self) -> Set[Tuple[int, int]]:
        """Coloca el '42' en el centro. Devuelve vacío si no cabe."""
        if self.width < PATTERN_W + 2 or self.height < PATTERN_H + 2:
            return set()
        ox = self.width // 2 - 3
        oy = (self.height - PATTERN_H) // 2
        return {(ox + x, oy + y) for x, y in PATTERN_42}

    def open_wall(self, x: int, y: int, direction: int) -> None:
        """Abre la pared en 'direction' y la de la vecina (coherencia)."""
        dx, dy, opposite = MOVES[direction]
        self.grid[y][x] &= ~direction
        self.grid[y + dy][x + dx] &= ~opposite

    def close_wall(self, x: int, y: int, direction: int) -> None:
        """Cierra la pared en 'direction' y la de la vecina (coherencia)."""
        dx, dy, opposite = MOVES[direction]
        self.grid[y][x] |= direction
        self.grid[y + dy][x + dx] |= opposite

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
        for px, py in self.pattern_42:
            visited[py][px] = True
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
            stack.append((x + dx, y + dy))

    def solve(self, start: Tuple[int, int], goal: Tuple[int, int]) -> str:
        """Camino más corto de start a goal (BFS), en letras N, E, S, W."""
        letters = {N: "N", E: "E", S: "S", W: "W"}
        came_from: Dict[Tuple[int, int], Tuple[Tuple[int, int], int]] = {}
        queue = deque([start])
        visited = {start}
        while queue:
            x, y = queue.popleft()            # el primero de la cola
            if (x, y) == goal:
                break                         # el agua llegó a la salida
            for direction, (dx, dy, _) in MOVES.items():
                if self.grid[y][x] & direction:
                    continue
                nxt = (x + dx, y + dy)
                if nxt in visited:                       # DECISIÓN 2
                    continue
                visited.add(nxt)
                came_from[nxt] = ((x, y), direction)
                queue.append(nxt)
        # reconstruir: de la salida hacia atrás siguiendo las flechas
        path: List[str] = []
        cell = goal
        while cell != start:
            prev, direction = came_from[cell]
            path.append(letters[direction])
            cell = prev
        path.reverse()
        return "".join(path)

    def _dead_ends(self) -> List[Tuple[int, int]]:
        """Celdas con 3 paredes cerradas (callejones), sin contar el 42."""
        result: List[Tuple[int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if cell in (7, 11, 13, 14) and (x, y) not in self.pattern_42:
                    result.append((x, y))
        return result

    def _is_open_block(self, bx: int, by: int) -> bool:
        """True si el bloque 3x3 con esquina (bx, by) no tiene paredes dentro."""
        for y in range(by, by + 3):
            for x in range(bx, bx + 3):
                cell = self.grid[y][x]
                if x < bx + 2 and cell & E:
                    return False
                if y < by + 2 and cell & S:
                    return False
        return True

    def _would_make_plaza(self, x: int, y: int) -> bool:
        """True si algún bloque 3x3 que contiene (x, y) está abierto."""
        for by in range(y - 2, y + 1):
            for bx in range(x - 2, x + 1):
                inside = (0 <= bx <= self.width - 3
                          and 0 <= by <= self.height - 3)
                if inside and self._is_open_block(bx, by):
                    return True
        return False

    def braid(self) -> None:
        """Quita callejones abriendo una pared más (modo Pac-Man)."""
        for x, y in self._dead_ends():
            if self.grid[y][x] not in (7, 11, 13, 14):
                continue                              # ya no es callejón
            options: List[int] = []
            for direction, (dx, dy, _) in MOVES.items():
                nx, ny = x + dx, y + dy
                inside = 0 <= nx < self.width and 0 <= ny < self.height
                closed = self.grid[y][x] & direction
                if inside and closed and (nx, ny) not in self.pattern_42:
                    options.append(direction)
            self.rng.shuffle(options)                 # al azar, con semilla
            for direction in options:
                self.open_wall(x, y, direction)       # pruebo
                if self._would_make_plaza(x, y):                  # HUECO 1
                    self.close_wall(x, y, direction)                          # HUECO 2
                else:
                    break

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
    print(maze.solve((0,0), (4, 3)))
    print(maze._dead_ends())
    test = MazeGenerator(2, 1)
    test.open_wall(0, 0, E)
    print(test.to_hex_lines())
    test.close_wall(0, 0, E)
    print(test.to_hex_lines())
    plaza = MazeGenerator(3, 3)
    for y in range(3):
        for x in range(3):
            if x < 2:                plaza.open_wall(x, y, E)
            if y < 2:
                plaza.open_wall(x, y, S)
    print(plaza.to_hex_lines(), plaza._is_open_block(0, 0))
    plaza.close_wall(1, 1, E)
    print(plaza.to_hex_lines(), plaza._is_open_block(0, 0))
    plaza.open_wall(1, 1, E)
    print(plaza._would_make_plaza(1, 1))   # True: vuelve a ser plaza
    plaza.close_wall(1, 1, E)
    print(plaza._would_make_plaza(1, 1))   # False
    pac = MazeGenerator(5, 4, seed=42)
    pac.generate_perfect()
    pac.braid()
    for linea in pac.to_hex_lines():
        print(linea)
    print(pac._dead_ends())