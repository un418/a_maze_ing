from time import sleep
from typing import Generator

from config_parser import ConfigData
from maze_render import AsciiMazeRender, clear_term
from mazegen.generator import Braider, Cell, Maze, MazeGenDFS


def maze_generation(val_data: ConfigData) -> tuple[Maze, AsciiMazeRender, list[str]]:
    """Build and animate a maze using the configured generation mode.

    Args:
        val_data: Validated settings for the maze and its generation mode.

    Returns:
        The generated maze, its renderer, and a list of status messages.

    Raises:
        MazeLogoError: If the entry or exit is on a logo cell.
        BraiderError: If fewer than two loops can be created.
    """
    status_lines: list[str] = []
    # Creates grid with every wall closed
    maze = Maze(val_data.WIDTH, val_data.HEIGHT, val_data.ENTRY, val_data.EXIT)
    # Object that holds perfect maze generation
    mazegen = MazeGenDFS(maze, val_data.SEED)
    # Too small for logo message:
    if not maze.logo_coords:
        status_lines.append("Skipped logo generation. Maze too small.")
    # renderer object
    render = AsciiMazeRender(maze)
    # Starting on a clean screen, then drawing each generator step
    clear_term()
    animate_generation(render, mazegen.gen(), val_data.ANIMATION_SPEED)
    # modding perfect maze to generate non-Perfect
    if not val_data.PERFECT:
        braider = Braider(mazegen.maze)
        braider.gen_braiding()
        render.flush(render.frame())
    if not val_data.PERFECT:
        status_lines.append("Added Braiding! non-Perfect maze created :)")
    return mazegen.maze, render, status_lines


def animate_generation(
    render: AsciiMazeRender,
    maze_generator: Generator[Cell, None, int],
    anim_speed: float,
) -> int:
    """Draw each step of DFS maze generation in the terminal.

    Args:
        render: Renderer attached to the maze being carved.
        maze_generator: Iterator that yields the current cell and returns
            the operation count when carving finishes.
        anim_speed: Speeds up the animation (higher is faster), 0 skips
            the pause.

    Returns:
        The number of DFS operations, including moves and backtracks.
    """
    while True:
        try:
            cursor = next(maze_generator)
        except StopIteration as finished:
            op_count: int = finished.value
            return op_count
        render.flush(render.frame(cursor=cursor))
        if anim_speed > 0:
            sleep(1 / (1500 * anim_speed))
