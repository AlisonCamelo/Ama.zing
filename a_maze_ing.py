"""Programa principal de A-Maze-ing."""

import os
import sys
from typing import Optional, Tuple

from config_parser import ConfigError, MazeConfig, load_config
from mazegen.maze_generator import MazeGenerator
from display import MazeView, color_name, render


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
    lines.append(f"{exit_point[0]},{exit_point[1]}")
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


def new_maze(cfg: MazeConfig, seed: Optional[int]) -> MazeView:
    """Genera un laberinto, lo guarda y devuelve su vista."""
    maze = MazeGenerator(cfg.width, cfg.height, seed)
    if not maze.pattern_42:
        print("Aviso: el laberinto es demasiado pequeño para el '42'",
              file=sys.stderr)
    if cfg.entry in maze.pattern_42 or cfg.exit in maze.pattern_42:
        raise ConfigError("ENTRY o EXIT caen dentro del patrón '42'")
    maze.generate_perfect()
    if not cfg.perfect:
        maze.braid()
    route = maze.solve(cfg.entry, cfg.exit)
    write_output(cfg.output_file, maze, cfg.entry, cfg.exit, route)
    print(f"Laberinto guardado en {cfg.output_file}")
    return build_view(maze, cfg.entry, cfg.exit, route)


def main() -> int:
    """Genera el laberinto, escribe el fichero y lo dibuja en la terminal."""
    show_path = False
    color_index = 0
    if len(sys.argv) != 2:
        print("Uso: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        cfg = load_config(sys.argv[1])
    except ConfigError as error:
        print(f"Error de configuración: {error}", file=sys.stderr)
        return 1
    if os.path.realpath(cfg.output_file) == os.path.realpath(sys.argv[1]):
        print("Error de configuración: OUTPUT_FILE no puede ser el "
              "propio fichero de configuración", file=sys.stderr)
        return 1
    try:
        view = new_maze(cfg, cfg.seed)
    except (ConfigError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    while True:
        print(render(view, show_path, color_index))
        print("\n=== A-Maze-ing ===")
        print("1. Regenerar")
        print("2. Mostrar/ocultar camino")
        print(f"3. Cambiar color (actual: {color_name(color_index)})")
        print("4. Salir")
        try:
            option = input("Opción (1-4): ").strip()
        except EOFError:
            print()
            return 0
        if option == "1":
            try:
                view = new_maze(cfg, None)
            except (ConfigError, OSError) as error:
                print(f"Error: {error}", file=sys.stderr)
        elif option == "2":
            show_path = not show_path
        elif option == "3":
            color_index += 1
        elif option == "4":
            return 0
        else:
            print("Opción no válida")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrumpido por el usuario.", file=sys.stderr)
        sys.exit(130)
