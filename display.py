"""Representación del laberinto en la terminal."""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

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


# (nombre, codigo de color ANSI de 256 colores) para los muros
WALL_COLORS: List[Tuple[str, int]] = [
    ("gris", 250),
    ("verde", 34),
    ("naranja", 208),
    ("azul", 33),
    ("rosa", 205),
]
PATH_COLOR = 51
ENTRY_COLOR = 201
EXIT_COLOR = 196
PATTERN_COLOR = 244
RESET = "\033[0m"

# marcas internas del lienzo
WALL, OPEN, ROUTE, START, GOAL, PATTERN = "#", " ", ".", "E", "X", "4"


def color_name(color_index: int) -> str:
    """Nombre del color de muros que corresponde a un indice."""
    return WALL_COLORS[color_index % len(WALL_COLORS)][0]


def paint(color: int) -> str:
    """Devuelve dos espacios con fondo de color (una 'celda' visual)."""
    return f"\033[48;5;{color}m  {RESET}"


def build_canvas(view: MazeView, show_path: bool) -> List[List[str]]:
    """Convierte la cuadricula en un lienzo de (2h+1) x (2w+1) marcas.

    La celda (x, y) ocupa la posicion (2y+1, 2x+1) del lienzo; las
    posiciones pares son muros o pasillos entre celdas.

    Args:
        view: Datos del laberinto a dibujar.
        show_path: True para marcar el camino mas corto.

    Returns:
        Lienzo indexado como canvas[fila][columna].

    Raises:
        ValueError: Si el camino contiene una letra invalida.
    """
    height = len(view.grid)
    width = len(view.grid[0])
    canvas = [[WALL] * (2 * width + 1) for _ in range(2 * height + 1)]
    for y in range(height):
        for x in range(width):
            cx, cy = 2 * x + 1, 2 * y + 1
            cell = view.grid[y][x]
            canvas[cy][cx] = OPEN
            if not cell & NORTH:
                canvas[cy - 1][cx] = OPEN
            if not cell & EAST:
                canvas[cy][cx + 1] = OPEN
            if not cell & SOUTH:
                canvas[cy + 1][cx] = OPEN
            if not cell & WEST:
                canvas[cy][cx - 1] = OPEN
    for x, y in view.pattern_42:
        canvas[2 * y + 1][2 * x + 1] = PATTERN
    if show_path:
        x, y = view.entry
        canvas[2 * y + 1][2 * x + 1] = ROUTE
        for letter in view.path:
            if letter not in MOVES:
                raise ValueError(f"letra inválida en el camino: '{letter}'")
            dx, dy = MOVES[letter]
            canvas[2 * y + 1 + dy][2 * x + 1 + dx] = ROUTE
            x += dx
            y += dy
            canvas[2 * y + 1][2 * x + 1] = ROUTE
    canvas[2 * view.entry[1] + 1][2 * view.entry[0] + 1] = START
    canvas[2 * view.exit[1] + 1][2 * view.exit[0] + 1] = GOAL
    return canvas


def render(view: MazeView, show_path: bool, color_index: int) -> str:
    """Dibuja el laberinto como texto para mostrarlo en la terminal.

    Args:
        view: Datos del laberinto a dibujar.
        show_path: True para resaltar el camino más corto.
        color_index: Posición en la lista de colores de los muros.

    Returns:
        El laberinto dibujado, listo para imprimir.

    Raises:
        ValueError: Si el camino contiene una letra inválida.
    """
    wall_color = WALL_COLORS[color_index % len(WALL_COLORS)][1]
    colors = {
        WALL: wall_color,
        ROUTE: PATH_COLOR,
        START: ENTRY_COLOR,
        GOAL: EXIT_COLOR,
        PATTERN: PATTERN_COLOR,
    }
    lines: List[str] = []
    for row in build_canvas(view, show_path):
        parts: List[str] = []
        for mark in row:
            if mark == OPEN:
                parts.append("  ")
            else:
                parts.append(paint(colors[mark]))
        lines.append("".join(parts))
    return "\n".join(lines)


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
    print(render(example, True, 0))
