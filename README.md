_This project has been created as part of the 42 curriculum by adaferna, apinho-a._

# A-Maze-ing

## Table of Contents

- [Description](#description)
- [Instructions](#instructions)
- [Config file](#config-file)
- [Maze generation](#maze-generation)
  - [Algorithm](#algorithm)
  - [Why this algorithm](#why-this-algorithm)
- [Maze solving](#maze-solving)
  - [Algorithm](#algorithm-1)
  - [Why this algorithm](#why-this-algorithm-1)
- [Reusable module](#reusable-module)
  - [Usage](#usage)
- [License](#license)
- [Team and project management](#team-and-project-management)
  - [Roles](#roles)
  - [Planning](#planning)
  - [Tools](#tools)
- [Bonus](#bonus)
- [Resources](#resources)
  - [AI Usage](#ai-usage)

## Description

The goal of this project is to build a **maze generator** in Python.

The program reads a config file, generates a random maze (reproducible with a seed), writes it to a file in hexadecimal and displays it in the terminal.

Two kinds of maze, picked with the `PERFECT` key:
- **Perfect** (`PERFECT=True`): exactly one path between the entry and the exit, no loop at all.
- **Pac-Man board** (`PERFECT=False`): every corridor is reachable, with loops and almost no dead-end. The centre, between the 4 and the 2 of the logo, is an open corridor.

Each maze shows a **"42"** logo in the middle, made of fully closed cells (when the maze is big enough).

The generation part is meant to be reused: it ships as a standalone pip package, `mazegen`.

## Instructions

**Requirements**: Python 3.10+ (with `venv`) and [Poetry](https://python-poetry.org/) 2.3+.

```bash
python3 -m pip install --user pipx   # install pipx, if not already installed
python3 -m pipx ensurepath           # then open a new terminal
pipx install poetry                  # install Poetry, if not already installed
pipx upgrade poetry                  # if older than 2.3
```

```bash
make install    # install the dependencies in a virtual env
make run        # generate a maze from config.txt
```

Or with another config file:

```bash
make run CONFIG=<config_file>
```

Other rules:

```bash
make debug         # run the program under pdb
make test          # run our pytest tests
make analyzer      # run the program, then analyze its maze (CONFIG=<file>)
make lint          # check the code with flake8 and mypy
make lint-strict   # same, with mypy --strict
make build         # build the mazegen wheel at the repo root
make clean         # remove the caches and generated mazes
make fclean        # clean, plus the built wheel
make vclean        # remove the Poetry virtual envs of this project
```

- **Line length**: `.flake8` raises it to 99 characters, the max allowed by PEP 8.

## Config file

One `KEY=VALUE` pair per line. Lines starting with `#` are comments.

```ini
# Maze size, in cells
WIDTH=20
HEIGHT=15

# Coordinates x,y
ENTRY=0,0
EXIT=19,14

OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
ANIMATION_SPEED=1
```

| Key | Description |
| --- | --- |
| `WIDTH`, `HEIGHT` | Maze size, in cells |
| `ENTRY`, `EXIT` | Entry and exit coordinates `x,y`, different and inside the maze |
| `OUTPUT_FILE` | File the maze is written to |
| `PERFECT` | `True` for a perfect maze, `False` for a Pac-Man board |
| `SEED` | Seed of the random generator |
| `ANIMATION_SPEED` | Factor from `0` to `1` applied to the pause between animation frames: `1` is the default speed, lower is faster, `0` removes the pause, so no animation |

- Every key is mandatory except `SEED` and `ANIMATION_SPEED`, and a key can only appear once.
- `x` is the column, `y` the row, and `0,0` is the top-left corner.

## Maze generation

### Algorithm

**Randomized depth-first search**, also called the *recursive backtracker*. It's written with an explicit stack instead of recursion.

1. Start from a cell and mark it as visited.
2. Pick a random unvisited neighbour, open the wall between the two cells and move there.
3. If there is no unvisited neighbour left, go back to the previous cell.
4. Stop when the stack is empty: every cell has been visited.

The cells of the "42" logo are marked as visited before starting, so the DFS never opens them and they stay fully closed.

### Why this algorithm

- **Simple to write**: a stack, a set of visited cells, and one wall opened at each step.
- **Always a perfect maze**: like every spanning-tree algorithm, each cell is reached exactly once, so there is no loop and no closed-off area.

## Maze solving

### Algorithm

**Dead-end filling**. Instead of looking for the path, the solver removes everything that is *not* the path.

1. Find every dead end: a cell with only one opening left (3 walls closed), except the entry and the exit.
2. Wall it up: close its last opening, on both sides. Its neighbour may now become a dead end too.
3. Do it again, pass after pass, until there is no dead end left.
4. Only the path from the entry to the exit is still open: walk it from the entry, there is only one way to go at each cell.

### Why this algorithm

Mostly because it looks cool. In the animation, every dead-end corridor shrinks back at the same time, one cell per pass, until only the solution is left. A BFS or an A\* would find the path just as well, but watching them is much less fun.

## Reusable module

- **What**: the `mazegen` package, with the maze generation and solving. It's used through one class, `MazeGenerator`.
- **Not included**: config parsing, output file and display stay in the application.
- **How**: build the wheel with `make build`, then install and use it as below.

### Usage

```bash
pip install mazegen-0.1.0-py3-none-any.whl
```

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,      # in cells, at least 8
    height=15,     # in cells, at least 8
    entry=(0, 0),  # (x, y), (0, 0) is top-left
    exit=(19, 14),
    perfect=True,  # False: adds loops
    seed=42,       # optional, reproducible maze
)

print(maze.grid[0][0].wall)  # grid[y][x]
print(maze.solution)  # shortest path of (x, y)
```

- **Walls**: `cell.wall` is the sum of the closed walls: North 1, East 2, South 4, West 8 (`3` = north and east).
- **Logo**: `cell.logo` is `True` for the fully closed cells of the "42" logo.

## License

- **MIT**, see [LICENSE.md](LICENSE.md). It covers the whole repository, `mazegen` included.
- **Reuse**: later projects can use, modify and distribute `mazegen`, as long as they keep the copyright and license notice.

## Team and project management

### Roles

- **adaferna**: maze generation, solver and terminal render.
- **apinho-a**: config file parsing and validation.

Each of us owns some parts, but we stay up to date on each other's:

- **Sharing**: we share what we do, so both of us know the other's parts.
- **Kanban**: we brainstorm together when we define the tasks on the board.
- **PR reviews**: reviewing the other's code is how we learn it, and the other's point of view often helps improve it.

### Planning

> Your anticipated planning and how it evolved until the end - _From Subject_

### Tools

- **GitHub Projects**: a kanban board to follow our tasks.
- **Slack**: to share news and stay in touch day to day.
- **Issues and pull requests**: one issue per task, one branch per issue, and every PR is reviewed by the other teammate before it's merged into `master`.

## Bonus

- **Animated generation**: the maze is drawn while it's being carved, with a cursor on the current cell, so you can watch the backtracking.

## Resources

- [Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm) and [Maze-solving algorithm](https://en.wikipedia.org/wiki/Maze-solving_algorithm) on Wikipedia: the classic algorithms, all in one place.
- [Randomized Depth-First Search Algorithm for Maze Generation](https://medium.com/@nacerkroudir/randomized-depth-first-search-algorithm-for-maze-generation-fb2d83702742) by Nacer Kroudir
- [Maze Generation Algorithms - An Exploration](https://professor-l.github.io/mazes/): each algorithm animated, with a short explanation.
- [Choose a License](https://choosealicense.com/): to pick the license of the reusable module.
- [Obsidian.md](https://obsidian.md/) to take notes while working on this project. You can find them [here](https://github.com/un418/42.common.core/blob/master/_docs/99_Projects/M2_A-Maze_Ing.md).

### AI Usage

Claude (Anthropic) was used during this project for:
- **Clarifying concepts**: graphs and spanning trees, maze algorithms, bitmasks, packaging.
- **Project management**: tidying the GitHub Projects board (formatting the issues, filling in labels, assignees and status). Only the tedious part: it never suggested solutions or design approaches, which stay ours.
- **Docstrings**: drafting the Google-style docstrings.
- **This README**: structure and English.
- **Code diagrams**: drawn with the Excalidraw MCP in [docs/diagram/](docs/diagram/), and kept up to date with [this prompt](docs/diagram/UPDATE_PROMPT.md).

AI-assisted or not, every change goes through a PR reviewed by the other teammate.
