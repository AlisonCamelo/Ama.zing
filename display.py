"""Draw the maze in the terminal."""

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
    """Data needed to draw the maze."""

    grid: List[List[int]]
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    path: str
    pattern_42: Set[Tuple[int, int]]


def path_cells(entry: Tuple[int, int], path: str) -> Set[Tuple[int, int]]:
    """Convert a path in letters to the set of cells it crosses.

    Args:
        entry: Starting cell (x, y).
        path: Path as N, E, S and W letters.

    Returns:
        The (x, y) cells of the path.

    Raises:
        ValueError: If the path contains an invalid letter.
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
    """Check that shared walls match in both cells.

    Args:
        grid: Maze grid, with the closed walls as bits.

    Returns:
        True if every shared wall is coherent.
    """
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
    ("rosa", 198),
    ("azul", 19),
    ("rojo", 196),
]
PATH_COLOR = 255
ENTRY_COLOR = 39
EXIT_COLOR = 226
PATTERN_COLOR = 25
RESET = "\033[0m"

# marcas internas del lienzo
WALL, OPEN, ROUTE, START, GOAL, PATTERN = "#", " ", ".", "E", "X", "4"


def color_name(color_index: int) -> str:
    """Get the name of a wall colour.

    Args:
        color_index: Position of the colour in the list (it wraps around).

    Returns:
        The name of the colour.
    """
    return WALL_COLORS[color_index % len(WALL_COLORS)][0]


def paint(color: int) -> str:
    """Paint one visual 'cell': two spaces with a background colour.

    Args:
        color: ANSI 256-colour code.

    Returns:
        The text with the colour codes.
    """
    return f"\033[48;5;{color}m  {RESET}"


def build_canvas(view: MazeView, show_path: bool) -> List[List[str]]:
    """Convert the grid to a canvas of (2h+1) x (2w+1) marks.

    Args:
        view: Maze to draw.
        show_path: Whether to draw the shortest path.

    Returns:
        The rows of the canvas.

    Raises:
        ValueError: If the path contains an invalid letter.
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
    """Draw the maze as text for the terminal.

    Args:
        view: Maze to draw.
        show_path: Whether to draw the shortest path.
        color_index: Position of the wall colour in the list.

    Returns:
        The text ready to print.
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
