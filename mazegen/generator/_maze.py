"""Maze grid container."""

from mazegen.core import Dir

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
        corridor_coords: (x, y) of the open corridor between the 4 and the
            2, from top to bottom. Empty if the maze is too small.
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
            entry: (x, y) of the entry.
            exit: (x, y) of the exit.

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
        logo = Logo(width, height)
        self.logo_coords = logo.gen_coordset()
        self.corridor_coords = logo.gen_corridor()
        if entry in self.logo_coords or exit in self.logo_coords:
            raise MazeLogoError("Entry or Exit coordinates in logo!")
        for x, y in self.logo_coords:
            self.grid[y][x].logo = True
        # open each corridor cell to the one above, the top one to the maze
        for x, y in self.corridor_coords:
            self.grid[y][x].wall -= Dir.N.value
            self.grid[y - 1][x].wall -= Dir.S.value
