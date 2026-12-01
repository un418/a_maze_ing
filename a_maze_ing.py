"""
Generate, display, solve, and export a maze.

Usage:
    python3 a_maze_ing.py config.txt

The configuration selects perfect or non-perfect mode and specifies
the output file for the maze and its solution.
"""

import sys

from maze_app import (
    BraiderError,
    ConfigData,
    ImporterError,
    MazeLogoError,
    OutputFile,
    SolverError,
    ValidationError,
    config_importer,
    hide_term_cursor,
    maze_generation,
    maze_solver,
    show_term_cursor,
)

if __name__ == "__main__":
    try:
        # Importing configData Block
        try:
            val_data: ConfigData = config_importer(sys.argv)
        except (ValueError, ValidationError, OSError, ImporterError) as e:
            print(f"Config error: {e}", file=sys.stderr)
            sys.exit(42)
        try:
            # Cursor hidden during animations
            hide_term_cursor()
            # Generating a maze Block
            try:
                maze, render, status_lines = maze_generation(val_data)
            except (MazeLogoError, BraiderError) as e:
                print(f"Maze Generation Error: {e}", file=sys.stderr)
                sys.exit(42)
            # Solving the maze
            try:
                solution = maze_solver(val_data, maze, render, status_lines)
            except SolverError as e:
                print(f"Maze Solving Error: {e}", file=sys.stderr)
                sys.exit(42)
        finally:
            # Shown again, even after Ctrl+C or an error
            show_term_cursor()
        # Output file Generation
        try:
            OutputFile(maze, val_data.OUTPUT_FILE, solution).constructor()
        except (ValueError, OSError) as e:
            print(f"Output file generation error: {e}", file=sys.stderr)
            sys.exit(42)
    except (KeyboardInterrupt, EOFError):
        print("\n Program interrupted by user...")
