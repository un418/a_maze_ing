"""Open passages in a generated maze to reduce dead ends and add loops."""

from mazegen.core import Dir, OppDir, Step

from ._cell import Cell
from ._logo import Logo
from ._maze import Maze


class BraiderError(Exception):
    def __init__(self, message="Couldn't generate a valid non-perfect maze!"):
        self.message = message

    def __str__(self) -> str:
        return self.message


class Braider:
    """Braid a generated maze in place with at least two independent loops.

    Start with a connected, acyclic maze so each accepted wall opening adds
    one independent loop.

    Attributes:
        maze: Generated maze to modify during braiding.
    """

    def __init__(self, maze: Maze):
        """Store the generated maze to braid.

        Args:
            maze: Maze to modify after generation.
        """
        self.maze = maze

    def gen_braiding(self) -> None:
        """Reduce dead ends and create at least two independent loops.

        Open the corridor between the 4 and the 2 of the logo first. Then
        try the closed sides of each dead end outside the logo until an
        opening is accepted or all its sides have been tried. If fewer than
        two loops were added, try closed walls elsewhere in the maze.

        Raises:
            BraiderError: If fewer than two loops can be created.
        """
        dead_ends: list[int] = [
            14,
            13,
            11,
            7,
        ]  # all 3 closed wall combos: 1110/1101/1011/0111
        grid: list[list[Cell]] = self.maze.grid
        loop_count: int = self._open_corridor()

        for row in grid:
            for cell in row:
                if cell.wall in dead_ends and not cell.logo:
                    closed_sides: list[str] = self._closed_detection(cell)
                    for side in closed_sides:
                        if self._valid_open(cell, Dir[side]):
                            loop_count = loop_count + 1
                            break

        if loop_count < 2:
            loop_count = loop_count + self._add_extra_loops(2 - loop_count)
        if loop_count < 2:
            raise BraiderError

    def _open_corridor(self) -> int:
        """Open the walls of the corridor between the 4 and the 2.

        An opening that would create a 3x3 open area is skipped.

        Returns:
            Number of walls opened.
        """
        opened: int = 0
        logo = Logo(self.maze.width, self.maze.height)
        for x, y, side in logo.gen_corridor():
            cell: Cell = self.maze.grid[y][x]
            # the DFS may have opened it already
            if cell.wall & side and self._valid_open(cell, side):
                opened = opened + 1
        return opened

    @staticmethod
    def _closed_detection(cell: Cell) -> list[str]:
        """List the directions whose wall bits are set on a cell.

        Args:
            cell: Cell whose wall mask is inspected.

        Returns:
            Names of the cell's closed sides, such as N and E.
        """
        closed_sides: list = []

        for direction in Dir:
            if cell.wall & direction:
                closed_sides.append(direction.name)

        return closed_sides

    def _valid_open(self, curr_cell: Cell, side: Dir) -> bool:
        """Try to open a closed wall from a non-logo cell.

        Reject moves outside the grid or into the logo. Restore both wall
        masks if the opening creates a fully open 3x3 square.

        Args:
            curr_cell: Cell on the starting side of the wall.
            side: Direction of the closed wall to try.

        Returns:
            True if the opening was kept, or False if it was rejected.
        """
        offset_x, offset_y = Step[side.name].value
        neighbor_y = curr_cell.y + offset_y
        neighbor_x = curr_cell.x + offset_x
        grid: list[list[Cell]] = self.maze.grid
        if not (
            0 <= neighbor_y < self.maze.height and 0 <= neighbor_x < self.maze.width
        ):  # In case the neighbour is outside the maze!
            return False
        neighbor_cell: Cell = grid[neighbor_y][neighbor_x]
        if neighbor_cell.logo:
            return False
        neighbor_wall_bkp: int = neighbor_cell.wall
        curr_wall_bkp: int = curr_cell.wall
        curr_cell.wall = curr_cell.wall - side
        neighbor_cell.wall = neighbor_cell.wall - Dir[OppDir[side.name].value]
        if self._3x3_scan():
            curr_cell.wall = curr_wall_bkp
            neighbor_cell.wall = neighbor_wall_bkp
            return False
        return True

    def _3x3_scan(self) -> bool:
        """Detect any 3x3 square with all 12 internal walls open.

        Returns:
            True if a fully open square exists, or False otherwise.
        """
        grid: list[list[Cell]] = self.maze.grid
        for top in range(self.maze.height - 2):
            for left in range(self.maze.width - 2):
                open_walls = 0

                for y in range(top, top + 3):
                    for x in range(left, left + 3):
                        cell = grid[y][x]

                        if x < left + 2 and not (cell.wall & Dir.E):
                            open_walls += 1
                        if y < top + 2 and not (cell.wall & Dir.S):
                            open_walls += 1

                if open_walls == 12:
                    return True

        return False

    def _add_extra_loops(self, needed: int) -> int:
        """Try to add the remaining loops after the dead-end pass.

        Scan the closed sides of all non-logo cells, stopping when enough
        openings have been kept or no candidates remain.

        Args:
            needed: Positive number of additional loops to add.

        Returns:
            Number of openings kept, up to `needed`.
        """
        grid: list[list[Cell]] = self.maze.grid
        added: int = 0
        for row in grid:
            for cell in row:
                if not cell.logo:
                    closed_sides: list[str] = self._closed_detection(cell)
                    for side in closed_sides:
                        if self._valid_open(cell, Dir[side]):
                            added = added + 1
                            if added == needed:
                                return added

        return added
