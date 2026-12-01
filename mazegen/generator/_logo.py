"""Logo drawn in the middle of the maze as fully closed cells."""

from mazegen.core import Dir


class MazeLogoError(Exception):
    """Raised if the entry or exit coordinates are on a logo cell."""

    def __init__(self, message: str = "Unknown Maze Logo error") -> None:
        """Create the error.

        Args:
            message: Error description.
        """
        super().__init__(message)


class Logo:
    """Computes which cells form the logo, centred in the maze.

    Attributes:
        width: Number of columns of the maze.
        height: Number of rows of the maze.
        center: (x, y) of the grid's centre cell.
    """

    def __init__(self, width: int, height: int) -> None:
        """Compute the logo centre for a `width` x `height` maze.

        Args:
            width: Number of columns of the maze.
            height: Number of rows of the maze.
        """
        self.width = width
        self.height = height
        self.center = (width // 2, height // 2)

    def gen_coordset(self) -> set[tuple[int, int]]:
        """Generate the coordinates of the logo's fully closed cells.

        Returns:
            Set of (x, y) coordinates the generator must leave closed.
            Empty if the width < 9 or height < 8: the logo is skipped.
        """
        if self.width < 9 or self.height < 8:
            return set()  # empty set means the maze is too small.
        logo_coords: list[tuple[int, int]] = []
        size = 3

        x_center, y_center = self.center
        # 4 - from top to bottom
        x, y = x_center - size, y_center - size
        logo_coords.append((x, y))
        for _ in range(size - 1):
            y += 1
            logo_coords.append((x, y))
        for _ in range(size - 1):
            x += 1
            logo_coords.append((x, y))
        for _ in range(size - 1):
            y += 1
            logo_coords.append((x, y))
        # 2 - from top to bottom
        x, y = x_center + 1, y_center - size
        logo_coords.append((x, y))
        for _ in range(size - 1):
            x += 1
            logo_coords.append((x, y))
        for _ in range(size - 1):
            y += 1
            logo_coords.append((x, y))
        for _ in range(size - 1):
            x -= 1
            logo_coords.append((x, y))
        for _ in range(size - 1):
            y += 1
            logo_coords.append((x, y))
        for _ in range(size - 1):
            x += 1
            logo_coords.append((x, y))

        return set(logo_coords)

    def gen_corridor(self) -> list[tuple[int, int, Dir]]:
        """Generate the walls to open in the corridor between the 4 and the 2.

        From bottom to top: the first 3 cells are open north and south, the
        4th is fully open, the 5th is open except on the east (the 2).

        Returns:
            (x, y, side) of each wall to open. Empty if the logo is skipped.
        """
        if self.width < 9 or self.height < 8:
            return []
        x, y = self.center
        return [
            (x, y + 1, Dir.S),  # 1st cell, opens on the maze below
            (x, y + 1, Dir.N),
            (x, y, Dir.N),
            (x, y - 1, Dir.N),
            (x, y - 2, Dir.N),  # 4th cell: fully open
            (x, y - 2, Dir.W),
            (x, y - 2, Dir.E),
            (x, y - 3, Dir.N),  # 5th cell: only the east wall stays closed
            (x, y - 3, Dir.W),
        ]
