from time import sleep


def pause(base_delay: float, speed: float) -> None:
    """Sleep between two animation frames, shorter when speed is higher.

    Args:
        base_delay: Delay in seconds at the default speed (0.5).
        speed: Animation speed, from 0 (no animation) to 1 (fastest).
            The caller skips the frame when it is 0.
    """
    sleep(base_delay * 0.5 / speed)
