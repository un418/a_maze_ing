"""Pydantic model of the config data."""

from pydantic import BaseModel, Field, field_validator, model_validator


class ConfigData(BaseModel):
    """
    Pydantic BaseModel that validates config data. No defaults for mandatories.
    The project says that all of these values (except 'SEED' and
    'ANIMATION_SPEED') are mandatory.
    They cannot have default values and pydantic should raise an exception

    Attributes:
        WIDTH: Number of columns, at least 1.
        HEIGHT: Number of rows, at least 1.
        ENTRY: (x, y) of the entry, inside the maze.
        EXIT: (x, y) of the exit, inside the maze and not on the entry.
        OUTPUT_FILE: Path of the output file, 1 to 50 characters.
        PERFECT: True for a perfect maze.
        SEED: Optional, None gives a random maze.
        ANIMATION_SPEED: Optional, 1 by default. Higher is faster, 0 skips
            the pauses.

    Raises:
        ValidationError: If the parsed data violates constraints.
    """

    WIDTH: int = Field(ge=1)
    HEIGHT: int = Field(ge=1)
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str = Field(min_length=1, max_length=50)
    PERFECT: bool
    SEED: int | None = None
    ANIMATION_SPEED: float = Field(default=1, ge=0)

    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def tuple_conv(cls, coords: str) -> tuple[int, int]:
        """
        Converting 'ENTRY' and 'EXIT' to tuple[int, int].
        Before BaseModel check.

        Args:
            coords: Raw "x,y" string from the config file.

        Returns:
            The (x, y) coordinates as integers.

        Raises:
            ValueError: if 'ENTRY' or 'EXIT' isn't exactly two integers
        """
        x, y = coords.split(",")
        return (int(x), int(y))

    @model_validator(mode="after")
    def validation(self) -> "ConfigData":
        """
        Custom validation for entry and exit coordinates.

        Returns:
            The validated model, unchanged.

        Raises:
            ValueError: for entry and exit coordinate violation.
        """
        if self.ENTRY == self.EXIT:
            raise ValueError("entry and exit coordinates cannot be the same")

        # Entry check
        x, y = self.ENTRY
        if x >= self.WIDTH or y >= self.HEIGHT:
            raise ValueError(
                "entry coordinates cannot be larger/equal to the maze's size"
            )
        if x < 0 or y < 0:
            raise ValueError("entry coordinates cannot be less than zero")

        # Exit check
        x, y = self.EXIT
        if x >= self.WIDTH or y >= self.HEIGHT:
            raise ValueError(
                "exit coordinates cannot be larger/equal to the maze's size"
            )
        if x < 0 or y < 0:
            raise ValueError("exit coordinates cannot be less than zero")

        return self
