"""
Generate, display, solve, and export a maze.

Usage:
    python3 a_maze_ing.py config.txt

The configuration selects perfect or non-perfect mode and specifies
the output file for the maze and its solution.
An interactive menu then allows to regenerate the maze, show or hide the
path, change the wall color, or quit.
"""

import sys

from maze_app import (
    BraiderError,
    ConfigData,
    ImporterError,
    Maze,
    MazeLogoError,
    OutputFile,
    SolverError,
    ValidationError,
    clear_term,
    config_importer,
    hide_term_cursor,
    maze_generation,
    maze_solver,
    show_menu,
    show_term_cursor,
)
from maze_render._ascii_render import AsciiMazeRender


def gen_solve_export(
    val_data: ConfigData,
) -> tuple[Maze, AsciiMazeRender, list[str], list[tuple[int, int]]]:
    """Generate and solve a maze, then write the output file.

    Args:
        val_data: Validated settings of the maze.

    Returns:
        The maze, its renderer, the status messages and the solution as
        (x, y) coordinates.

    Raises:
        SystemExit: With code 42 if generation, solving or export fails.
    """
    # Cursor hidden during animations
    hide_term_cursor()
    try:
        # Generating a maze Block
        try:
            maze, render, status_lines = maze_generation(val_data)
        except (MazeLogoError, BraiderError) as e:
            print(f"Maze Generation Error: {e}", file=sys.stderr)
            sys.exit(42)
        # Solving the maze
        try:
            anim = False
            solution = maze_solver(val_data, maze, render, anim)
        except SolverError as e:
            print(f"Maze Solving Error: {e}", file=sys.stderr)
            sys.exit(42)
        # Messages printed once generation and solving are done
        for status in status_lines:
            print(status)
    finally:
        # Shown again, even after Ctrl+C or an error
        show_term_cursor()
    # Output file Generation
    try:
        OutputFile(maze, val_data.OUTPUT_FILE, solution).constructor()
    except (ValueError, OSError) as e:
        print(f"Output file generation error: {e}", file=sys.stderr)
        sys.exit(42)

    return maze, render, status_lines, solution


if __name__ == "__main__":
    try:
        # Importing configData Block
        try:
            val_data: ConfigData = config_importer(sys.argv)
        except ValidationError as e:
            for error in e.errors(include_url=False):
                message: str = error["msg"].removeprefix("Value error, ")
                if error["loc"]:
                    message = f"{error['loc'][0]} {message}"
                print(f"Config Error: {message}")
            sys.exit(42)

        except (ValueError, OSError, ImporterError) as e:
            print(f"Config error: {e}", file=sys.stderr)
            sys.exit(42)
        maze, render, status_lines, solution = gen_solve_export(val_data)
        # Menu after full maze workflow
        show_solution = False
        while True:
            clear_term()
            # Perfect: keep the solved maze. Non-perfect: show the original
            if not val_data.PERFECT:
                render.attach(maze)
            render.flush(render.frame(show_solution, solution))
            # Printed again, the clear above erases them
            for status in status_lines:
                print(status)
            choice = show_menu()
            if choice == "1":
                new_val_data = val_data.model_copy(update={"SEED": None})
                maze, render, status_lines, solution = gen_solve_export(
                    new_val_data
                )
            if choice == "2":
                show_solution = not show_solution
                if show_solution:
                    anim = True
                    try:
                        maze_solver(val_data, maze, render, anim)
                    except SolverError as e:
                        print(f"Maze Solving Error: {e}", file=sys.stderr)
                        sys.exit(42)
                else:
                    # switch back to generated maze
                    render.attach(maze)
            if choice == "3":
                render.advance_color_theme()
            if choice == "4":
                break

    except (KeyboardInterrupt, EOFError):
        print("\n Program interrupted by user...")
    # Keep generic exception catching with meaningful output for the user
    except Exception as e:
        print(f"Unmanaged Exception: {e.__class__.__name__}: {e}")
        sys.exit(42)
