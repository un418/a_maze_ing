"""Logo drawn in the middle of the maze as fully closed cells."""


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
        # Fixes logo blocking exit coordinates in some mazes with width 8
        if width == 8:
            self.center = (self.center[0] - 1, self.center[1])

    def gen_coordset(self) -> set[tuple[int, int]]:
        """Generate the coordinates of the logo's fully closed cells.

        Returns:
            Set of (x, y) coordinates the generator must leave closed.
            Empty if the width or height is below 8: the logo is skipped.
        """
        if self.width < 8 or self.height < 8:
            return set()  # empty set means the maze is too small.
        logo_coords: list[tuple[int, int]] = []
        scale_factor = 0  # TODO (Bonus) Scaling
        # scale factor = ..... (depends on width and height)
        size = 3 + scale_factor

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

    def gen_corridor(self) -> list[tuple[int, int]]:
        """Generate the coordinates of the corridor between the 4 and the 2.

        Returns:
            (x, y) coordinates from top to bottom, over the logo's height.
            Empty if the logo is skipped.
        """
        logo_coords = self.gen_coordset()
        if not logo_coords:
            return []
        rows = [y for _, y in logo_coords]
        return [(self.center[0], y) for y in range(min(rows), max(rows) + 1)]
