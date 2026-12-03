"""Solve a maze, with an optional animation of the solver."""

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
    anim: bool,
) -> list[tuple[int, int]]:
    """
    Select a solver and run it on the maze.

    Args:
        val_data: Validated settings that select the solver.
        maze: Generated maze to solve.
        render: Terminal renderer used during solving.
        anim: True to draw the solver step by step.

    Returns:
        A list of (x, y) coordinates from entry to exit, inclusive.

    Raises:
        SolverError: If the selected solver fails.
    """
    # Non perfect step
    if not val_data.PERFECT:
        solved_path = non_perfect_solver(maze, render, val_data.ANIMATION_SPEED, anim)
    else:
        solved_path = perfect_solver(maze, render, val_data.ANIMATION_SPEED, anim)

    return solved_path


def non_perfect_solver(
    maze: Maze,
    render: AsciiMazeRender,
    anim_speed: float,
    anim: bool,
) -> list[tuple[int, int]]:
    """
    Find the shortest path with BFS, optionally animating the route.

    Args:
        maze: Generated maze, which may contain loops.
        render: Terminal renderer used to draw the path.
        anim_speed: Speeds up the animation (higher is faster), 0 skips
            the pause.
        anim: True to draw the path step by step.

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
        if anim:
            render.flush(render.frame(mode="default"))
            if anim_speed > 0:
                sleep(1 / (60 * anim_speed))

    return solved_path


def perfect_solver(
    maze: Maze,
    render: AsciiMazeRender,
    anim_speed: float,
    anim: bool,
) -> list[tuple[int, int]]:
    """
    Fill the dead ends, optionally animated, and record the remaining route.

    Dead-end filling runs on the solver's copy of the maze. Once filling
    finishes, walk the remaining corridor to record the solution.

    Args:
        maze: Generated perfect maze to solve.
        render: Terminal renderer, attached to the solver's working copy
            when `anim` is True.
        anim_speed: Speeds up the animation (higher is faster), 0 skips
            the pause.
        anim: True to draw the filling step by step.

    Returns:
        The path as (x, y) coordinates, including both endpoints.

    Raises:
        SolverError: If a dead end has no opening, or the walk finds several
            open directions.
    """
    # Solving Perfect
    solver = DeadEndSolver(maze)
    if anim:
        render.attach(solver.maze)

    solver_iter = solver.fill_dead_end()
    try:
        while solver_iter:
            next(solver_iter)
            if anim:
                frame = render.frame(mode="default")
                render.flush(frame)
                if anim_speed > 0:
                    sleep(1 / (750 * anim_speed))
    except StopIteration:
        pass

    pop_solution = solver.solve()  # Populate solver.solution
    for x in pop_solution:
        pass
    return solver.solution
