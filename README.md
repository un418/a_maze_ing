_This project has been created as part of the 42 curriculum by adaferna, apinho-a._

# A-Maze-ing

## Table of Contents

- [Description](#description)
- [Instructions](#instructions)
  - [Run with the project's virtual environment](#run-with-the-projects-virtual-environment)
  - [Terminal controls](#terminal-controls)
  - [Make targets](#make-targets)
- [Configuration file](#configuration-file)
- [Generation and solving](#generation-and-solving)
- [Output format](#output-format)
- [Reusable module](#reusable-module)
- [Team and project management](#team-and-project-management)
  - [Roles](#roles)
  - [Planning and retrospective](#planning-and-retrospective)
  - [Tools](#tools)
- [Resources](#resources)
  - [AI usage](#ai-usage)

## Description

A-Maze-ing generates a maze from a configuration file, finds a shortest route, writes the result in hexadecimal, and displays the maze in an interactive terminal. The generator and solver can also be used from another Python project through the `mazegen` package.

The default configuration generates a non-perfect, Pac-Man-style board. Its corridors are connected, the four corners and centre are playable, and there are at least two independent loops. A perfect maze has exactly one route between any two playable cells. Both modes use fully closed cells to draw a “42” when the grid is large enough.

## Instructions

Use Python 3.10 or later, Make, and Poetry 2.3 or later. If you have pipx and need to install Poetry, run `pipx install "poetry>=2.3"`.

### Run with the project's virtual environment

From the repository root, run these commands in Bash or Zsh. `make install` installs the dependencies. `source` activates the environment Poetry selected for the project, so the plain `python3` command uses those dependencies.

```bash
make install
source "$(poetry env info --path)/bin/activate"
python3 a_maze_ing.py config.txt
```

The script takes one configuration file. To use a different file, run `python3 a_maze_ing.py path/to/config.txt`. Run `deactivate` when you are finished. You can also use `make run` or `make run CONFIG=tests/perfect-config.txt` to run through Poetry.

### Terminal controls

After generation and solving finish, enter a menu number and press Enter.

| Choice | Action |
| --- | --- |
| `1` | Generate, solve, display, and export a new maze with the same settings and a fresh random seed. |
| `2` | Toggle the coloured shortest-path overlay. Perfect mode keeps the view produced by dead-end filling. |
| `3` | Cycle through the wall colours. |
| `4` | Quit. |

The entry is marked in green and the exit in red. Generation is animated so you can see the depth-first search carve the grid and backtrack. The solving animation shows dead ends being sealed in perfect mode and draws the shortest route in non-perfect mode.

### Make targets

| Target | Action |
| --- | --- |
| `make install` | Install the project and its dependencies with Poetry. |
| `make run` | Run the application with `config.txt`. |
| `make debug` | Start the application in Python's `pdb` debugger. |
| `make test` | Run the pytest suite. |
| `make analyzer` | Run the app, then analyze the exported maze with the script supplied by the subject. |
| `make lint` | Run Flake8 and the subject's required mypy checks. |
| `make lint-strict` | Run Flake8 and run mypy with `--strict`. |
| `make build` | Build the `mazegen` wheel at the repository root. |
| `make clean` | Remove Python and mypy caches and generated files matching `*maze.txt`. |
| `make fclean` | Run `make clean` and remove the root `mazegen-*.whl`. |
| `make vclean` | Remove the Poetry virtual environments for this project. |

Use `CONFIG=path/to/config.txt` to select another file for `run`, `debug`, or `analyzer`. To analyze an existing export directly, run `python3 tests/maze_analyzer.py maze.txt` in the activated environment. Add `--max-dead-ends 0` to check whether a non-perfect export meets the no-real-dead-ends bonus criterion.

## Configuration file

Use one `KEY=VALUE` pair per line with uppercase keys. The parser ignores blank lines and lines beginning with `#` and trims whitespace around keys and values. Each key can appear once. Supply a value for every key you include.

```ini
# Size in cells
WIDTH=20
HEIGHT=15

# Coordinates are x,y
ENTRY=0,0
EXIT=19,14

OUTPUT_FILE=maze.txt
PERFECT=False

# Optional settings
SEED=42
ANIMATION_SPEED=1
```

| Key | Required | Meaning |
| --- | --- | --- |
| `WIDTH`, `HEIGHT` | Yes | Columns and rows in cells. Use positive integers up to 10,000. The grid must fit two distinct endpoints and, for non-perfect mode, at least two independent loops. |
| `ENTRY`, `EXIT` | Yes | Distinct `x,y` coordinates inside the grid and outside any logo cell. `0,0` is the top-left cell and `x` is the column. |
| `OUTPUT_FILE` | Yes | Output path, 1–50 characters. A relative path is resolved from the directory where you run the program. An existing file at that path is overwritten. |
| `PERFECT` | Yes | `True` selects a perfect maze. `False` selects a non-perfect maze and is the value in [the supplied configuration](config.txt). |
| `SEED` | No | Integer used to reproduce generation with the same settings. Omit it for a fresh seed. |
| `ANIMATION_SPEED` | No | Nonnegative speed factor. `1` is the default, `2` halves the pauses between frames, and `0` removes the pauses while still drawing frames. |

The logo needs at least 9 columns and 8 rows. If either dimension is smaller, the application prints a message and generates the maze without the logo.

## Generation and solving

The generator starts with every wall closed and reserves the cells that form the “42”. It uses **randomized depth-first search**, also called recursive backtracking, with an explicit stack. At each step it chooses an unvisited neighbour, opens the shared wall on both cells, and moves there. When it runs out of neighbours, it backtracks.

We chose this algorithm because opening one passage to each newly visited cell creates a spanning tree over the playable cells. That gives the perfect mode connectivity and a unique route by construction. The explicit stack avoids Python's recursion limit and makes it straightforward to draw each carving and backtracking step.

For a non-perfect maze, **braiding** opens additional walls, starting at dead ends. Each accepted opening adds one independent loop. If the dead-end pass adds fewer than two loops, the braider tries other closed walls. It keeps the outer border and logo closed and rejects openings that would create a fully open 3×3 area.

The CLI solves a perfect maze by sealing dead ends on a working copy until it can walk the unique route from entry to exit. For non-perfect mazes it uses **breadth-first search** (BFS), which finds a shortest route by exploring outward in order of distance from the entry. The standalone library uses BFS in both modes.

## Output format

The output has one row per line and one hexadecimal digit per cell. Each set bit represents a closed wall.

| Direction | North | East | South | West |
| --- | --- | --- | --- | --- |
| Bit value | `1` | `2` | `4` | `8` |

For example, `3` means the north and east walls are closed. After the grid comes a blank line, then the entry coordinates, exit coordinates, and shortest path on three separate lines. The path is a series of `N`, `E`, `S`, and `W` moves from the entry to the exit. Every line ends with a newline.

## Reusable module

The standalone `mazegen` package exposes the `MazeGenerator` class. It takes dimensions, endpoints, a generation mode, and an optional seed. Creating an instance generates and solves the maze. Configuration parsing, terminal rendering, and text export belong to the CLI.

From this repository, rebuild the wheel with `make build`. Install the wheel with pip in the virtual environment of the project that will use it. If you run the install from a different directory, use the path to the wheel in this checkout.

```bash
python3 -m pip install ./mazegen-0.1.0-py3-none-any.whl
```

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=False,
    seed=42,
)

cell = maze.grid[0][0]  # grid[y][x] of cells
print(cell.wall)        # closed-wall bitmask
print(cell.logo)        # whether this cell belongs to the "42"
print(maze.solution)    # shortest path as (x, y) pairs, including both endpoints
```

The module has its own [usage notes](mazegen/README.md). The repository and package use the [MIT license](LICENSE.md), which permits reuse and distribution under its terms.

## Team and project management

### Roles

- **adaferna** built the initial maze generator, dead-end solver, and terminal renderer, and led the Makefile, packaging, and CI work.
- **apinho-a** built the configuration parser and validator, outputfile export, non-perfect braider and BFS solver, and integrated the CLI workflow and interactive menu.
- Both of us reviewed changes, tested edge cases, and worked on making the application and package usable.

### Planning and retrospective

Our first goal was to turn the perfect maze prototype into a CLI with a config file and export. We then added braiding and BFS for non-perfect mazes, built the interactive menu, and split out the `mazegen` package.

Splitting the work, reviewing pull requests, and testing with fixed seeds helped us integrate both modes. Next time, we'd test small mazes and install the wheel in a clean environment earlier.

We could have the CLI use `mazegen` directly and let the terminal renderer subscribe to generation and solving steps.

### Tools

We used GitHub Issues and Projects to track work, pull requests for review, and Slack to coordinate. Poetry and Make handle development commands. Pytest and the subject's analyzer check generated files, and GitHub Actions runs lint and tests. We used Obsidian for project notes and Excalidraw for the [code diagrams](docs/diagram/).

## Resources

- Background on maze generation and spanning trees. [Maze generation algorithms](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- Background on breadth-first search, dead-end filling, and other maze solvers. [Maze-solving algorithms](https://en.wikipedia.org/wiki/Maze-solving_algorithm)
- Interactive visual explanations of generation strategies. [Maze Generation Algorithms: An Exploration](https://professor-l.github.io/mazes/)
- Python's seeded random generator. [Python `random` documentation](https://docs.python.org/3/library/random.html)
- Virtual environment management and activation. [Poetry documentation](https://python-poetry.org/docs/managing-environments/)

### AI usage

- **Claude** helped explain graphs, maze algorithms, bitmasks, and packaging. It also helped organise the project board, draft docstrings and README text, and turn code structure into Excalidraw diagrams.
- **Codex** helped review code, checking requirements, reproduce edge cases, and draft README instructions.
