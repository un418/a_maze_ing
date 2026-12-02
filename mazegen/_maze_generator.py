"""Single entry point to generate and solve a maze."""

from mazegen.generator import Braider, Maze, MazeGenDFS
from mazegen.solver import BFSsolver


class MazeGenerator:
    """A maze, generated and solved as soon as it is created.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: (x, y) of the entry.
        exit: (x, y) of the exit.
        grid: Rows of cells, indexed as `grid[y][x]`.
        solution: (x, y) coordinates of a shortest path, from the entry
            to the exit, both included.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool,
        seed: int | None = None,
    ) -> None:
        """Generate the maze, then solve it.

        Args:
            width: Number of columns, at least 1.
            height: Number of rows, at least 1.
            entry: (x, y) of the entry, inside the maze.
            exit: (x, y) of the exit, inside the maze.
            perfect: True for a single path between any two cells, False
                to open extra walls (loops, fewer dead ends).
            seed: Same seed and parameters give the same maze. None gives
                a random one.

        Raises:
            ValueError: If the width or height is below 1, the entry and
                exit are the same, or one of them is outside the maze.
            MazeLogoError: If the entry or exit is on a logo cell.
            BraiderError: If the braider could not make at least 2 loops.
            SolverError: If no path leads to the exit.
        """
        # Inputs Guard
        if width < 1 or height < 1:
            raise ValueError("Width and Height must be at least 1")
        if entry == exit:
            raise ValueError("Entry and Exit cannot be on the same position")
        for coords in (entry, exit):
            x, y = coords
            if x >= width or y >= height:
                raise ValueError("Coordinates cannot be larger/equal to the maze's size")
            if x < 0 or y < 0:
                raise ValueError("Coordinates cannot be less than zero")

        _maze = Maze(width=width, height=height, entry=entry, exit=exit)

        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit

        # generation
        for _ in MazeGenDFS(_maze, seed).gen():
            pass
        if not perfect:
            Braider(_maze).gen_braiding()

        # solving
        self.solution = BFSsolver(_maze).solver()

        # save grid for client access at the end
        self.grid = _maze.grid
