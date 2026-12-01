from time import sleep

from config_parser import ConfigData
from maze_render import AsciiMazeRender
from mazegen.core import CellState
from mazegen.generator import Maze
from mazegen.solver import BFSsolver, DeadEndSolver


def maze_solver(
    val_data: ConfigData,
    maze: Maze,
    render: AsciiMazeRender,
) -> list[tuple[int, int]]:
    """
    Select a solver and run it on the maze.

    Args:
        val_data: Validated settings that select the solver.
        maze: Generated maze to solve.
        render: Terminal renderer used during solving.

    Returns:
        A list of (x, y) coordinates from entry to exit, inclusive.

    Raises:
        SolverError: If the selected solver reports a solving failure.
        KeyError: If the perfect solver runs out of forward moves.
    """
    # Non perfect step
    if not val_data.PERFECT:
        solved_path = non_perfect_solver(maze, render)
    else:
        solved_path = perfect_solver(maze, render)

    return solved_path


def non_perfect_solver(
    maze: Maze, render: AsciiMazeRender
) -> list[tuple[int, int]]:
    """
    Find the shortest path with BFS and animate the resulting route.

    Args:
        maze: Generated maze, which may contain loops.
        render: Terminal renderer used to draw the path.

    Returns:
        The shortest path as (x, y) coordinates, including both endpoints.

    Raises:
        SolverError: If BFS cannot reach the exit.
    """

    # Solving non-Perfect
    solver = BFSsolver(maze)
    render.attach(solver.maze)

    solved_path = solver.solver()
    for x, y in solved_path:
        solver.maze.grid[y][x].state = CellState.SOLVER_VISITED
        render.flush(render.frame(mode="default"))
        sleep(1 / 60)

    return solved_path


def perfect_solver(
    maze: Maze, render: AsciiMazeRender
) -> list[tuple[int, int]]:
    """
    Animate dead-end filling and record the remaining route.

    Dead-end filling runs on the solver's copy of the maze. Once filling
    finishes, walk the remaining corridor to record the solution.

    Args:
        maze: Generated perfect maze to solve.
        render: Terminal renderer to attach to the solver's working copy.

    Returns:
        The path as (x, y) coordinates, including both endpoints.

    Raises:
        SolverError: If dead-end filling encounters a sealed cell or the
            remaining path has multiple forward moves.
        KeyError: If the solver runs out of forward moves.
    """
    # Solving Perfect
    solver = DeadEndSolver(maze)
    render.attach(solver.maze)

    solver_iter = solver.fill_dead_end()
    try:
        while solver_iter:
            next(solver_iter)
            frame = render.frame(mode="default")
            render.flush(frame)
            sleep(1 / 750)
    except StopIteration:
        pass

    pop_solution = solver.solve()  # Populate solver.solution
    for x in pop_solution:
        pass
    return solver.solution
