_This project has been created as part of the 42 curriculum by adaferna, apinho-a._

# A-Maze-ing

## Table of Contents

- [Description](#description)
- [Instructions](#instructions)
  - [Interactive menu](#interactive-menu)
- [Config file](#config-file)
- [Maze generation](#maze-generation)
  - [Algorithm](#algorithm)
  - [Why this algorithm](#why-this-algorithm)
  - [Non-perfect mode: braiding](#non-perfect-mode-braiding)
- [Maze solving](#maze-solving)
  - [Algorithm](#algorithm-1)
  - [Why this algorithm](#why-this-algorithm-1)
  - [Non-perfect mode: BFS](#non-perfect-mode-bfs)
- [Output file](#output-file)
- [Reusable module](#reusable-module)
  - [Usage](#usage)
- [License](#license)
- [Team and project management](#team-and-project-management)
  - [Roles](#roles)
  - [Planning](#planning)
  - [What worked well and what could be improved](#what-worked-well-and-what-could-be-improved)
  - [Tools](#tools)
- [Bonus](#bonus)
- [Resources](#resources)
  - [AI Usage](#ai-usage)

## Description

The goal of this project is to build a **maze generator** in Python.

The program reads a config file, generates a random maze (reproducible with a seed), writes it to a file in hexadecimal and displays it in the terminal.

Two kinds of maze, picked with the `PERFECT` key:

- **Perfect** (`PERFECT=True`): exactly one path between the entry and the exit, no loop at all.
- **Pac-Man board** (`PERFECT=False`, the default config): every corridor is reachable, the four corners and the centre are open, with at least two loops and no dead-end.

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

To run it with the command from the subject, activate the Poetry virtual env first:

```bash
make install                                  # if not done yet
source "$(poetry env info --path)/bin/activate"
python3 a_maze_ing.py config.txt
deactivate                                    # leave the virtual env when done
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
- **Errors**: a missing file, a bad line or an impossible maze prints a clear message on stderr and exits, without a traceback.

### Interactive menu

Once the maze is generated and solved, type a number and press Enter:

| Choice | Action |
| --- | --- |
| `1` | Regenerate a new maze, with the same settings and a fresh random seed |
| `2` | Show / hide the shortest path |
| `3` | Change the wall colour |
| `4` | Quit |

- **Colours**: the entry is green, the exit is red.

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
PERFECT=False
SEED=42
ANIMATION_SPEED=1
```

| Key | Description |
| --- | --- |
| `WIDTH`, `HEIGHT` | Maze size, in cells, up to 10000 |
| `ENTRY`, `EXIT` | Entry and exit coordinates `x,y`, different, inside the maze and not on the "42" logo |
| `OUTPUT_FILE` | File the maze is written to, 1 to 50 characters, overwritten if it exists |
| `PERFECT` | `True` for a perfect maze, `False` for a Pac-Man board |
| `SEED` | Seed of the random generator |
| `ANIMATION_SPEED` | Animation speed factor, `0` or more: `1` is the default speed, higher is faster (`2` = twice as fast), `0` removes the pause, so no animation |

- Every key is mandatory except `SEED` and `ANIMATION_SPEED`, and a key can only appear once.
- Keys are uppercase. Blank lines are ignored, and spaces around keys and values are trimmed.
- `x` is the column, `y` the row, and `0,0` is the top-left corner.
- **Logo**: it needs at least 9 columns and 8 rows. If the maze is smaller, a message is printed and the maze is generated without it.
- **Without `SEED`**: each run gives a new maze.

## Maze generation

### Algorithm

**Randomized depth-first search**, also called the _recursive backtracker_. It's written with an explicit stack instead of recursion.

1. Start from a cell and mark it as visited.
2. Pick a random unvisited neighbour, open the wall between the two cells and move there.
3. If there is no unvisited neighbour left, go back to the previous cell.
4. Stop when the stack is empty: every cell has been visited.

The cells of the "42" logo are marked as visited before starting, so the DFS never opens them and they stay fully closed.

### Why this algorithm

- **Simple to write**: a stack, a set of visited cells, and one wall opened at each step.
- **Always a perfect maze**: like every spanning-tree algorithm, each cell is reached exactly once, so there is no loop and no closed-off area.

### Non-perfect mode: braiding

With `PERFECT=False`, the perfect maze from the DFS is then **braided**: extra walls are opened to remove dead-ends and add loops.

1. Find every dead-end: a cell with 3 walls closed, outside the logo.
2. Open one of its closed walls. In a perfect maze, each opened wall adds one independent loop.
3. If there are less than 2 loops after that, open other closed walls anywhere in the maze.
4. If 2 loops still can't be made, stop with an error.

An opening is refused if it would:

- **break the border**: the outer walls stay closed;
- **touch the logo**: its cells stay fully closed;
- **make a 3×3 open area**: after each opening, the braider scans the maze for a 3×3 square with all its inner walls open, and closes the wall back if it finds one.

**Why**: starting from a perfect maze keeps the full connectivity for free, and opening the dead-ends is exactly what a Pac-Man board needs: no corridor where the player gets trapped.

## Maze solving

### Algorithm

**Dead-end filling**. Instead of looking for the path, the solver removes everything that is _not_ the path.

1. Find every dead end: a cell with only one opening left (3 walls closed), except the entry and the exit.
2. Wall it up: close its last opening, on both sides. Its neighbour may now become a dead end too.
3. Do it again, pass after pass, until there is no dead end left.
4. Only the path from the entry to the exit is still open: walk it from the entry, there is only one way to go at each cell.

### Why this algorithm

Mostly because it looks cool. In the animation, every dead-end corridor shrinks back at the same time, one cell per pass, until only the solution is left. A BFS or an A\* would find the path just as well, but watching them is much less fun.

### Non-perfect mode: BFS

Dead-end filling only works when there is a single path: with loops, several corridors stay open. So with `PERFECT=False`, the solver is a **breadth-first search** (BFS).

1. Start from the entry, and visit the cells in order of distance: all cells 1 step away, then 2 steps, and so on.
2. Remember, for each cell, the cell it was reached from.
3. When the exit is reached, follow these links back to the entry.

**Why**: the first time BFS reaches the exit is always through a shortest path, which is what the output file needs.

The `mazegen` package always uses BFS, in both modes.

## Output file

- **Grid**: one line per row, one hexadecimal digit per cell.
- **Walls**: each digit is the sum of its closed walls: North 1, East 2, South 4, West 8 (`3` = north and east closed, `f` = all closed).
- **After the grid**: an empty line, then the entry `x,y`, the exit `x,y`, and the shortest path as `N`, `E`, `S`, `W` letters, each on its own line.

```
91393955553955511393
aaaaac3953a83956aaaa
...

0,0
19,14
EESSENNESSSENENWNEEEEESSWNWWSESSSEESSSSESSENNEESESESSWSEENESE
```

- **Check it**: `make analyzer` runs the subject's analysis script on the output file: wall coherence, and perfect maze or playable board.

## Reusable module

- **What**: the `mazegen` package, with the maze generation and solving. It's used through one class, `MazeGenerator`.
- **Not included**: config parsing, output file and display stay in the application.
- **How**: build the wheel with `make build`, then install and use it as below.

### Usage

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,      # in cells
    height=15,     # in cells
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
- **Solution**: `maze.solution` is the list of `(x, y)` cells from the entry to the exit, both included.

## License

- **MIT**, see [LICENSE.md](LICENSE.md). It covers the whole repository, `mazegen` included.
- **Reuse**: later projects can use, modify and distribute `mazegen`, as long as they keep the copyright and license notice.

## Team and project management

### Roles

- **adaferna**: maze generation, dead-end solver and terminal render, Makefile, packaging and CI.
- **apinho-a**: config file parsing and validation, output file, braiding and BFS solver, interactive menu.

Each of us owns some parts, but we stay up to date on each other's:

- **Sharing**: we share what we do, so both of us know the other's parts.
- **Kanban**: we brainstorm together when we define the tasks on the board.
- **PR reviews**: reviewing the other's code is how we learn it, and the other's point of view often helps improve it.

### Planning

- **Planned**: first a perfect maze prototype (DFS, logo, solver, render), then the application around it (config file, output file, seed), then the non-perfect mode, the menu and the package.
- **How it went**:
  - **Shared start.** Setting up the project together would have helped us agree on its architecture. Instead, the existing structure made apinho-a's onboarding harder rather than easier.
  - **Scope.** The project was more ambitious at the beginning, but time constraints led us to simplify it.
  - **Outcome.** Even so, we worked well together and delivered a working project with all the requirements and some bonus features.

### What worked well and what could be improved

- **Worked well**: splitting the work by parts, reviewing every PR, and aligning our development workflows via the Makefile.
- **To improve**
  - **`BFSsolver`.** Both `solver()` and `_is_valid_cell()` check the neighbour's bounds. Keep the check in `solver()` before it indexes the grid, and let `_is_valid_cell()` handle the logo check.
  - **`Braider`.** `gen_braiding()` and `_add_extra_loops()` both scan the grid and try opening walls. Extract that scan into a helper called twice from `gen_braiding()`. The first pass targets dead ends across the grid. The second runs if fewer than two loops were added, can try any non-logo cell, and stops when the maze has two loops.
  - `Braider`. `_3x3_scan()` scans the full maze for 3x3 openings. It could be optimized to only verify the imediate surroundings of the new proposed opening.
  - **`MazeGenerator`.** Have `gen_solve_export()` in `a_maze_ing.py` use `mazegen.MazeGenerator` for generation and solving. Make `AsciiMazeRender` opt-in  in the package so it can also be used for the project and library users can run it without terminal output. This would consolidate the workflow.
  - **Architecture.** Classes, methods and imports could be better organised to reduce code duplication and make the code easier to read and maintain.
  - **Animations.** Animate the `Braider` and the `BFSsolver` too, to match the DFS generation.

### Tools

- **GitHub Projects**: a kanban board to follow our tasks.
- **Slack**: to share news and stay in touch day to day.
- **Issues and pull requests**: one issue per task, one branch per issue, and every PR is reviewed by the other teammate before it's merged into `master`.

## Bonus

- **Animated generation**: the maze is drawn while it's being carved, with a cursor on the current cell, so you can watch the backtracking.
- **Animated solving**: the dead-ends shrink back in perfect mode, and the shortest path is drawn in non-perfect mode. `ANIMATION_SPEED` sets the speed.
- **No dead-end board**: the default (non-perfect) maze has no dead-end at all, checked with `python3 tests/maze_analyzer.py --max-dead-ends 0 maze.txt`.

## Resources

- [Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm) and [Maze-solving algorithm](https://en.wikipedia.org/wiki/Maze-solving_algorithm) on Wikipedia: the classic algorithms, all in one place.
- [Randomized Depth-First Search Algorithm for Maze Generation](https://medium.com/@nacerkroudir/randomized-depth-first-search-algorithm-for-maze-generation-fb2d83702742) by Nacer Kroudir
- [Maze Generation Algorithms - An Exploration](https://professor-l.github.io/mazes/): each algorithm animated, with a short explanation.
- [Choose a License](https://choosealicense.com/): to pick the license of the reusable module.
- [Poetry: managing environments](https://python-poetry.org/docs/managing-environments/): to find and activate the project's virtual env.

### AI Usage

Claude (Anthropic) was used during this project for:

- **Clarifying concepts**: graphs and spanning trees, maze algorithms, bitmasks, packaging.
- **Project management**: tidying the GitHub Projects board (formatting the issues, filling in labels, assignees and status). Only the tedious part: it never suggested solutions or design approaches, which stay ours.
- **Docstrings**: drafting the Google-style docstrings.
- **This README**: structure and English.
- **Code diagrams**: drawn with the Excalidraw MCP in [docs/diagram/](docs/diagram/), and kept up to date with [this prompt](docs/diagram/UPDATE_PROMPT.md).

Codex (OpenAI) was also used to review code, check the subject's requirements, reproduce edge cases and draft README instructions.

AI-assisted or not, every change goes through a PR reviewed by the other teammate.
