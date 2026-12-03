"""Load the config file given on the command line."""

from config_parser import ConfigData, config_validator


class ImporterError(Exception):
    """
    Indicate that the command expects exactly one config file argument.
    """

    def __init__(
        self,
        message: str = "Incorrect amount of arguments",
    ) -> None:
        """Attach the expected command to the argument error.

        Args:
            message: Explanation of the invalid argument count.
        """
        self.message = message + "\nUsage: python3 a_maze_ing.py config.txt"

    def __str__(self) -> str:
        """
        Return the usage message for an incorrect argument count.
        """
        return self.message


def config_importer(cl_arguments: list[str]) -> ConfigData:
    """Load and validate the config file passed on the command line.

    Args:
        cl_arguments: The script name followed by its command-line arguments.

    Returns:
        The validated maze configuration.

    Raises:
        ImporterError: If the command does not receive exactly one argument.
        OSError: If the config file cannot be opened or read.
        ValueError: If the file contains malformed or duplicate entries.
        ValidationError: If the config values fail validation.
    """
    if len(cl_arguments) < 2:
        raise ImporterError("Missing configuration file.")
    if len(cl_arguments) > 2:
        raise ImporterError("Too many arguments.")
    val_data: ConfigData = config_validator(cl_arguments[1])
    return val_data
