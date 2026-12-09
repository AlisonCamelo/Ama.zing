from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

"""Representación del laberinto en la terminal."""

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

MOVES: Dict[str, Tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}

height = len(view.grid)
width = len(view.grid[0])

canvas = [["#"] * (2 * width + 1) for _ in range(2 * height + 1)]


@dataclass
class MazeView:
    """Datos que necesita el dibujo del laberinto.

    Attributes:
        grid: Matriz grid[y][x] con valores 0-15. Cada bit a 1 indica
            un muro cerrado (N=1, E=2, S=4, W=8).
        entry: Coordenadas (x, y) de la entrada.
        exit: Coordenadas (x, y) de la salida.
        path: Camino más corto con las letras N, E, S, W.
        pattern_42: Coordenadas (x, y) de las celdas del patrón "42".
    """

    grid: List[List[int]]
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    path: str
    pattern_42: Set[Tuple[int, int]]


def path_cells(entry: Tuple[int, int], path: str) -> Set[Tuple[int, int]]:
    """Convierte un camino en letras en el conjunto de celdas que recorre.

    Args:
        entry: Coordenadas (x, y) de la celda de partida.
        path: Camino con las letras N, E, S, W.

    Returns:
        Conjunto con las coordenadas (x, y) de todas las celdas del
        camino, incluida la de partida.

    Raises:
        ValueError: Si el camino contiene una letra distinta de N, E,
            S o W.
    """
    x, y = entry
    cells: Set[Tuple[int, int]] = {(x, y)}
    for letter in path:
        if letter not in MOVES:
            raise ValueError(f"letra inválida en el camino: '{letter}'")
        dx, dy = MOVES[letter]
        x += dx
        y += dy
        cells.add((x, y))
    return cells


def check_walls(grid: List[List[int]]) -> bool:
    """Comprueba que los muros compartidos coinciden en ambas celdas."""
    height = len(grid)
    width = len(grid[0])
    for y in range(height):
        for x in range(width):
            if x + 1 < width:
                if bool(grid[y][x] & EAST) != bool(grid[y][x + 1] & WEST):
                    return False
            if y + 1 < height:
                if bool(grid[y][x] & SOUTH) != bool(grid[y + 1][x] & NORTH):
                    return False
    return True


def render(view: MazeView, show_path: bool, color_index: int) -> str:
    """Dibuja el laberinto como texto para mostrarlo en la terminal.

    Args:
        view: Datos del laberinto a dibujar.
        show_path: True para resaltar el camino más corto.
        color_index: Posición en la lista de colores de los muros.

    Returns:
        El laberinto dibujado, listo para imprimir.

    Raises:
        NotImplementedError: Pendiente de implementar.
    """
    raise NotImplementedError("render aún no está implementado")


if __name__ == "__main__":
    example = MazeView(
        grid=[[9, 5, 3], [10, 15, 10], [14, 13, 6]],
        entry=(0, 0),
        exit=(2, 2),
        path="EESS",
        pattern_42={(1, 1)},
    )
    print(check_walls(example.grid))
    print(sorted(path_cells(example.entry, example.path)))
