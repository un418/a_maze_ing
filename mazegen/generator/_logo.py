"""Logo drawn in the middle of the maze as fully closed cells."""

from ._maze import Maze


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
        maze: Maze the logo is placed in.
        center: (x, y) of the grid's centre cell.
    """

    def __init__(self, maze: Maze) -> None:
        """Bind the logo to `maze` and compute its centre.

        Args:
            maze: Maze the logo is placed in.
        """
        self.maze = maze
        self.center = (maze.width // 2, maze.height // 2)

    def gen_coordset(self) -> set[tuple[int, int]]:
        """Generate the coordinates of the logo's fully closed cells.

        Returns:
            Set of (x, y) coordinates the generator must leave closed.
            Empty if the width or height is below 8: the logo is skipped.

        Raises:
            MazeLogoError: If the entry or exit is on a logo cell.
        """
        if self.maze.width < 8 or self.maze.height < 8:
            return set()  # empty set means the maze is too small.
        logo_coords: list[tuple[int, int]] = []
        scale_factor = 0  # TODO (Bonus) Scaling
        # scale factor = ..... (depends on width and height)
        size = 3 + scale_factor

        x_center, y_center = self.center
        # Fixes logo blocking exit coordinates in some mazes with width 8
        if self.maze.width == 8:
            x_center = x_center - 1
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

        if self._check_entry_exit_logo(logo_coords):
            raise MazeLogoError("Entry or Exit coordinates in logo!")

        for x, y in logo_coords:
            self.maze.grid[y][x].logo = True  # Adds logo id to logo cells

        return set(logo_coords)

    def _check_entry_exit_logo(self, logo_coords: list[tuple[int, int]]) -> bool:
        """Check whether either maze endpoint overlaps the logo.

        Args:
            logo_coords: Candidate `(x, y)` coordinates of the logo.

        Returns:
            True when the entry or exit is among the candidate coordinates.
        """

        if self.maze.entry in logo_coords or self.maze.exit in logo_coords:
            return True
        return False
