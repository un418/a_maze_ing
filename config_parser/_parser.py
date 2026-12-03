"""Parse a 'KEY=VALUE' config file and validate it."""

from ._validator import ConfigData


def config_parser(config_name: str) -> dict[str, str]:
    """
    Builds a dictionary from the config file

    Args:
        config_name: Path to the config file.

    Returns:
        The keys and their values, as stripped strings.

    Raises:
        ValueError: If a line has no '=', an empty key or value, or a
            duplicate key.
        OSError: If the configuration file cannot be opened or read.
    """
    config_data: dict[str, str] = {}
    with open(config_name, "r") as config:
        for line in config:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                raise ValueError(f"{line} doesn't follow the 'KEY=VALUE' format")

            # Only splits first '='. Value can have a '='
            key, value = line.split("=", maxsplit=1)
            key = key.strip()
            value = value.strip()
            if not key or not value:
                raise ValueError(f"{line} doesn't follow the 'KEY=VALUE' format")

            if key in config_data:
                raise ValueError(f"{key} is duplicate")

            config_data[key] = value

    return config_data


def config_validator(filepath: str) -> ConfigData:
    """
    Handles the config import and validation.
    Returns object with validated data.

    Args:
        filepath: Path to the config file.

    Returns:
        The validated config data.

    Raises:
        ValidationError: If the parsed data violates 'ConfigData' constraints.
        ValueError: If the file has a malformed or duplicate entry.
        OSError: If the configuration file cannot be opened or read.
    """

    config_data: dict[str, str] = config_parser(filepath)
    # the same as unpacking the dict but mypy friendly
    return ConfigData.model_validate(config_data)
