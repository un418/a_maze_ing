"""Maze grid container."""

from ._cell import Cell
from ._logo import Logo, MazeLogoError


class Maze:
    """Grid of cells indexed as `grid[y][x]`.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        x_max: Index of the last column.
        y_max: Index of the last row.
        entry: Entry coordinates
        exit: Exit coordinates
        grid: Grid of cells.
        logo_coords: (x, y) of the logo cells. Empty if the maze is too
            small for the logo.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
    ) -> None:
        """Build a `width` x `height` grid of closed cells, with the logo.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: `(x, y)` coordinates of the entry cell.
            exit: `(x, y)` coordinates of the exit cell.

        Raises:
            MazeLogoError: If the entry or exit is on a logo cell.
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.x_max = width - 1
        self.y_max = height - 1
        self.grid: list[list[Cell]] = [
            [Cell(x, y) for x in range(self.width)] for y in range(self.height)
        ]
        self.logo_coords = Logo(width, height).gen_coordset()
        if entry in self.logo_coords or exit in self.logo_coords:
            raise MazeLogoError("Entry or Exit coordinates in logo!")
        for x, y in self.logo_coords:
            self.grid[y][x].logo = True
