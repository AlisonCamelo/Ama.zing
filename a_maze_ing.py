"""Programa principal de A-Maze-ing."""

import sys
from typing import Tuple

from config_parser import ConfigError, load_config
from mazegen.maze_generator import MazeGenerator
from display import MazeView, render


def write_output(
    filename: str,
    maze: MazeGenerator,
    entry: Tuple[int, int],
    exit_point: Tuple[int, int],
    route: str,
) -> None:
    """Escribe el laberinto en el formato del subject."""
    lines = maze.to_hex_lines()
    lines.append("")
    lines.append(f"{entry[0]},{entry[1]}")
    lines.append(f"{exit_point[0]},{exit_point[1]}")                                  # HUECO 1
    lines.append(route)
    with open(filename, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")


def build_view(
    maze: MazeGenerator,
    entry: Tuple[int, int],
    exit_point: Tuple[int, int],
    route: str,
) -> MazeView:
    """Empaqueta el laberinto en un MazeView para dibujarlo."""
    return MazeView(
        grid=maze.grid,
        entry=entry,
        exit=exit_point,
        path=route,
        pattern_42=maze.pattern_42,
    )


def main() -> int:
    """Lee el config, genera el laberinto y escribe el fichero, y dibuja el laberinto."""
    if len(sys.argv) != 2:
        print("Uso: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        cfg = load_config(sys.argv[1])
    except ConfigError as error:
        print(f"Error de configuración: {error}", file=sys.stderr)
        return 1

    maze = MazeGenerator(cfg.width, cfg.height, cfg.seed)
    if not maze.pattern_42:
        print("Aviso: el laberinto es demasiado pequeño para el '42'",
              file=sys.stderr)
    if cfg.entry in maze.pattern_42 or cfg.exit in maze.pattern_42:
        print("Error: ENTRY o EXIT caen dentro del patrón '42'",
               file=sys.stderr)
        return 1
    maze.generate_perfect()
    route = maze.solve(cfg.entry, cfg.exit)

    try:
        write_output(cfg.output_file, maze, cfg.entry, cfg.exit, route)
    except OSError as error:
        print(f"No se pudo escribir el fichero: {error}", file=sys.stderr)
        return 1
    print(f"Laberinto guardado en {cfg.output_file}")
    view = build_view(maze, cfg.entry, cfg.exit, route)
    print(render(view, show_path=True, color_index=0))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrumpido por el usuario.", file=sys.stderr)
        sys.exit(130)