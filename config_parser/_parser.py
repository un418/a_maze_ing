from ._validator import ConfigData


def config_parser(config_name: str) -> dict[str, str]:
    """Read key-value entries from a maze configuration file.

    Args:
        config_name: Path to the configuration file.

    Returns:
        A dictionary of stripped keys and values from the config entries.

    Raises:
        ValueError: If an entry lacks an equals sign or a key is duplicated.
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

            key, value = line.split(
                "=", maxsplit=1
            )  # Only splits first '='. Value can have a '='
            key = key.strip()
            value = value.strip()

            if key in config_data:
                raise ValueError(f"{key} is duplicate")

            config_data[key] = value

    return config_data


def config_validator(filepath: str) -> ConfigData:
    """Parse and validate a maze configuration file.

    Args:
        filepath: Path to the configuration file.

    Returns:
        The validated maze configuration.

    Raises:
        ValidationError: If the parsed data violates `ConfigData` constraints.
        ValueError: If the file contains malformed entries or duplicate keys.
        OSError: If the configuration file is missing or cannot be read.
    """

    config_data: dict[str, str] = config_parser(filepath)
    return ConfigData(**config_data)
