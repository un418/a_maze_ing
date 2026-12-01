"""Maze grid container."""

from ._cell import Cell


class Maze:
    """Grid of cells indexed as `grid[y][x]`.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        x_max: Index of the last column.
        y_max: Index of the last row.
        entry: Entry coordinates
        exit: Exit coordinates
        grid: Rows of fully closed cells.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
    ) -> None:
        """Build a `width` x `height` grid of fully closed cells.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: `(x, y)` coordinates of the entry cell.
            exit: `(x, y)` coordinates of the exit cell.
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
