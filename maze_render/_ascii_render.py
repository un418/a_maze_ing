"""ASCII maze rendering.

Classes:
    AsciiMazeRender: Terminal renderer showing the maze as ASCII boxes.
"""

from collections.abc import Callable
from typing import Generator, Literal

from mazegen.core import CellState, Dir
from mazegen.generator import Cell, Maze

RenderMode = Literal["default", "bits", "hex"]


def _render_default_box(wall: int, state: CellState | None) -> str:
    """Render a cell body in the default mode.

    Args:
        wall: Wall mask of the cell.
        state: Solver state of the cell, if any.

    Returns:
        Cell text spanning three terminal columns. Solver-visited cells
        include ANSI color codes.
    """
    if state is CellState.DEAD_END:
        return "▒▒▒"
    if state is CellState.SOLVER_VISITED:
        return f"{_solved_color}▓▓▓{_end_color}"
    if wall == 0b1111:
        return "███"
    return "   "


# Cell body renderers: (wall mask, solver state) -> box content
_BOX_RENDERERS: dict[RenderMode, Callable[[int, CellState | None], str]] = {
    "default": _render_default_box,
    "bits": lambda wall, state: f" {wall:04b} ",
    "hex": lambda wall, state: f" {wall:X} ",
}

# first color is for walls, second if for solution path
_color_themes: dict[str, tuple[str, str]] = {
    "standard": ("\033[39m", "\033[38;5;245m"),
    "blue": ("\033[38;5;39m", "\033[38;5;67m"),
    "green": ("\033[38;5;40m", "\033[38;5;65m"),
    "orange": ("\033[38;5;208m", "\033[38;5;137m"),
    "red": ("\033[38;5;203m", "\033[38;5;131m"),
}

_end_color: str = "\033[0m"

# Mid gray for solved cells, darker than the logo blocks
_solved_color: str = "\033[38;5;243m"


class AsciiMazeRender:
    """Renders a maze in the terminal as ASCII boxes.

    Attributes:
        maze: Maze currently rendered.
    """

    def __init__(self, maze: Maze) -> None:
        """Bind the renderer to `maze`.

        Args:
            maze: Maze to render.
        """
        self.maze = maze
        self._theme_gen = self._gen_color_theme()
        self._current_color_theme = next(self._theme_gen)  # first default color

    def attach(self, maze: Maze) -> None:
        """Render another maze from now on, e.g. the solver's working copy.

        Args:
            maze: Maze to render instead of the current one.
        """
        # TODO (#10) Maybe a second renderer can do the job, check later
        self.maze = maze

    def frame(
        self,
        show_solution: bool = False,
        solution: list[tuple[int, int]] = [],
        color_theme: str = "standard",
        mode: RenderMode = "default",
        cursor: Cell | None = None,
    ) -> str:
        """Render the maze as boxes.

        Args:
            show_solution: Whether to highlight the coordinates in `solution`.
            solution: Coordinates along the solution path, in `(x, y)` order.
            color_theme: Unused argument. The active theme supplies the colors.
            mode: How a cell body is rendered (see `_BOX_RENDERERS`).
            cursor: Cell to highlight, e.g. the generator's current cell.

        Returns:
            The whole maze as a multi-line string.
        """
        main_color, path_color = self._current_color_theme
        render_box = _BOX_RENDERERS[mode]
        box_size = len(render_box(0b1111, None))
        lines: list[str] = []
        # Colors
        horizontal = f"{main_color}-{_end_color}"
        vertical = f"{main_color}|{_end_color}"
        corner = f"{main_color}+{_end_color}"
        for row in self.maze.grid:
            top = ""
            mid = ""
            for cell in row:
                wall = cell.wall
                state = cell.state
                box = "░" * box_size if cell is cursor else render_box(wall, state)
                width = box_size  # len(box) would count color codes
                if (cell.x, cell.y) == self.maze.entry:
                    box = f"{_color_themes['green'][0]} ■ {_end_color}"  # Green for entry cell
                elif (cell.x, cell.y) == self.maze.exit:
                    box = (
                        f"{_color_themes['red'][0]} ■ {_end_color}"  # Red for exit cell
                    )
                elif (
                    show_solution and (cell.x, cell.y) in solution
                ):  # show solution toggle
                    box = f"{path_color} ■ {_end_color}"
                top += corner + (horizontal if wall & Dir.N else " ") * width
                mid += (vertical if wall & Dir.W else " ") + box
                if cell.x == self.maze.x_max:
                    top += corner
                    mid += vertical if wall & Dir.E else " "
            lines.append(top)
            lines.append(mid)
        # Last line
        bottom = ""
        for cell in self.maze.grid[-1]:
            wall = cell.wall
            width = len(render_box(wall, None))
            bottom += corner + (horizontal if wall & Dir.S else " ") * width
        lines.append(bottom + corner)
        return "\n".join(lines)

    def flush(self, frame: str) -> None:
        """Print `frame` from the top-left corner, over the previous one.

        Args:
            frame: Rendered maze, as returned by `frame()`.
        """
        print("\033[H" + frame)

    def advance_color_theme(self) -> None:
        """Select the next color theme for subsequent frames."""
        self._current_color_theme = next(self._theme_gen)

    def _gen_color_theme(self) -> Generator[tuple[str, str], None, None]:
        """Yield color pairs repeatedly in palette order.

        Yields:
            The ANSI codes for the wall color and the solution path color,
            in that order.
        """
        while True:
            for colors in _color_themes.values():
                yield colors
