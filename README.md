*This project has been created as part of the 42 curriculum by acamelo, brunofe2-.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, builds a random maze, hides a "42" pattern in its centre, finds the
shortest path from the entry to the exit, saves everything to a text file and
draws the maze in the terminal with colours.

It has two modes:

- **Perfect maze** (`PERFECT=True`): there is exactly one path between any two
  cells (no loops).
- **Pac-Man mode** (`PERFECT=False`): the perfect maze is "braided": dead ends
  are opened so the maze has loops and several routes, like a Pac-Man board.

The generator itself lives in a reusable package, `mazegen`, that can be
installed with `pip` and used in other projects.

## Instructions

### Requirements

- Python 3.10 or newer
- `make`

### Install

```bash
make install        # creates .venv and installs flake8, mypy and pytest
```

### Run

```bash
make run            # same as: .venv/bin/python a_maze_ing.py config.txt
python3 a_maze_ing.py config.txt
```

The program writes the maze to `OUTPUT_FILE`, draws it and shows a menu:

| Option | Action |
|---|---|
| 1 | Generate a new random maze (and overwrite the output file) |
| 2 | Show / hide the shortest path |
| 3 | Change the wall colour |
| 4 | Quit |

### Other Makefile rules

| Rule | What it does |
|---|---|
| `make debug` | Runs the program with `pdb` |
| `make lint` | `flake8` + `mypy` with the flags required by the subject |
| `make lint-strict` | `flake8` + `mypy --strict` |
| `make clean` | Removes `__pycache__`, `.mypy_cache` and `.pytest_cache` |

## Configuration file

One `KEY=VALUE` per line. Empty lines and lines starting with `#` are
ignored. Keys are not case-sensitive. A key may not appear twice.

| Key | Required | Format | Rules |
|---|---|---|---|
| `WIDTH` | yes | integer | between 2 and 200 |
| `HEIGHT` | yes | integer | between 2 and 200 |
| `ENTRY` | yes | `x,y` | inside the maze, not inside the "42" |
| `EXIT` | yes | `x,y` | inside the maze, not inside the "42", different from `ENTRY` |
| `OUTPUT_FILE` | yes | file name | where the maze is saved |
| `PERFECT` | yes | `True` / `False` | not case-sensitive |
| `SEED` | no | integer | same seed = same maze |

Example (`config.txt`):

```
# Default configuration of A-Maze-ing
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

Coordinates start at `0,0` (top-left corner); `x` grows to the right and `y`
grows down. If a value is wrong the program prints a clear error and exits
with code 1.

The "42" pattern needs a maze of at least 9 x 7 cells. In a smaller maze the
program prints a warning and generates the maze without the pattern.

## Output file

Each cell is one hexadecimal digit. Each bit set to 1 means that wall is
**closed**:

| Bit | Value | Wall |
|---|---|---|
| 0 | 1 | North |
| 1 | 2 | East |
| 2 | 4 | South |
| 3 | 8 | West |

For example `F` (15) is a cell with all four walls closed, which is how the
"42" cells are stored. After the grid there is an empty line, then the entry
(`x,y`), the exit (`x,y`) and the shortest path written with the letters
`N`, `E`, `S`, `W`.

## Algorithms

### Maze generation: Depth-First Search (recursive backtracker)

1. Start with every wall closed and mark the "42" cells as already visited,
   so the algorithm never opens them.
2. From the current cell, pick a random neighbour that has not been visited,
   open the wall between them and move there (push it on a stack).
3. If there is no unvisited neighbour, go back (pop the stack).
4. Stop when the stack is empty: every cell has been visited.

**Why this algorithm:** it always produces a perfect maze (every cell is
reached exactly once, so there are no loops and no closed areas), it is short
and easy to explain, and it creates long corridors that look good. We
implemented it with an explicit stack instead of recursion so a 200 x 200
maze does not hit Python's recursion limit.

### Pac-Man mode: braiding

For every dead end (a cell with 3 closed walls) we open one more wall towards
a neighbour, chosen at random. We never open a wall towards the border or the
"42", and we undo the change if it would create an open 3 x 3 area. Result:
no real dead ends and many alternative routes.

### Shortest path: Breadth-First Search

BFS explores the maze in layers (all cells at distance 1, then 2, ...), so the
first time it reaches the exit it has found the shortest path. We remember
where we came from for each cell and rebuild the path backwards from the exit.

## Reusable part: the `mazegen` package

The whole generator (`MazeGenerator`) is in the `mazegen` package. The ready
to install file is at the root of the repository:
`mazegen-1.0.0-py3-none-any.whl`.

### Install

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Build it again from the sources

```bash
pip install build
python3 -m build --wheel      # the new .whl is created in dist/
```

### Use it

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=15, seed=42)  # seed is optional
maze.generate_perfect()            # perfect maze
maze.braid()                       # optional: Pac-Man mode (adds loops)

path = maze.solve((0, 0), (19, 14))   # shortest path, e.g. "EESSE..."
grid = maze.grid                      # grid[y][x]: walls of each cell (0-15)
lines = maze.to_hex_lines()           # the grid as hexadecimal text
cells_42 = maze.pattern_42            # set of (x, y) cells of the "42"
```

| Method / attribute | Description |
|---|---|
| `MazeGenerator(width, height, seed=None)` | Creates a maze with all walls closed |
| `generate_perfect(start_x=0, start_y=0)` | Builds a perfect maze with DFS |
| `braid()` | Removes dead ends (Pac-Man mode) |
| `solve(start, goal)` | Returns the shortest path as `N`/`E`/`S`/`W` letters |
| `to_hex_lines()` | Returns each row as a hexadecimal string |
| `grid` | The maze: `grid[y][x]`, closed walls as bits |
| `pattern_42` | Set of `(x, y)` cells that draw the "42" |

## Team and project management

### Roles

- **acamelo (Alison Camelo):** configuration parser, maze generation
  (`MazeGenerator`), perfect and Pac-Man modes, shortest path, `mazegen`
  package.
- **brunofe2- (Bruno Fernández):** terminal display (`display.py`), menu and
  colours.

[PENDIENTE: confirmar con Bruno quién hizo `a_maze_ing.py`, el Makefile y los tests.]

### Planning and how it evolved

[PENDIENTE: escribid aquí cómo fue de verdad. Guía con lo que hay en el repo:]

- Week 1 (early December): reading the subject, splitting the work, first
  version of the display.
- Week 2: configuration parser and perfect maze generation.
- Week 3: "42" pattern, Pac-Man mode, shortest path, pip package.
- Final week: README, tests, internal review and submission.

### What worked well and what we would improve

[PENDIENTE: 2-3 frases cada uno, sinceras. Ejemplo: what worked: clear split
of the work; improve: start earlier, write tests from the beginning.]

### Tools

Git and GitHub, VS Code, flake8, mypy, pytest, `maze_analyzer.py` (the
checker provided by 42) to validate the output files.

## Resources

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)
- Jamis Buck, *Mazes for Programmers* (Pragmatic Bookshelf, 2015) and his
  blog posts about maze algorithms and "braid" mazes
- [Python documentation](https://docs.python.org/3/)
- [PEP 8](https://peps.python.org/pep-0008/) and
  [PEP 257](https://peps.python.org/pep-0257/)
- [Python Packaging User Guide](https://packaging.python.org/)

### Use of AI

We used AI (Claude) as a tutor: to explain concepts (bits for the walls, DFS,
BFS, packaging), to review our code and point out bugs, to check the output
with `maze_analyzer.py` on many sizes and seeds, and to help structure this
README. The design decisions and the code were written and understood by us;
we can explain every part of it.

[PENDIENTE: ajustad esta frase a lo que hizo cada uno con la IA, que sea verdad.]
