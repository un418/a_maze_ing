
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Any


class ConfigData(BaseModel):
    """Validate the required maze settings and optional random seed.

    Raises:
        ValidationError: If a required field is missing or a value fails
            validation, including an invalid entry or exit coordinate.
    """
    WIDTH: int = Field(ge=0, le=100)
    HEIGHT: int = Field(ge=0, le=100)
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str = Field(min_length=5, max_length=50)
    PERFECT: bool
    SEED: int | None = None

    @field_validator("ENTRY", "EXIT", mode='before')
    @classmethod
    def tuple_conv(cls, coords: str) -> tuple[int, int]:
        """Convert a comma-separated entry or exit into a coordinate pair.

        Args:
            coords: Coordinate text in `x,y` order.

        Returns:
            The `(x, y)` coordinate pair as integers.

        Raises:
            ValueError: If the coordinate count differs from two or a value
                fails integer conversion.
        """
        x, y = coords.split(',')
        return (int(x), int(y))


    @model_validator(mode='after')
    def validation(self) -> 'ConfigData':
        """Check that the entry and exit are distinct and inside the grid.

        Returns:
            The configuration with validated endpoints.

        Raises:
            ValueError: If the endpoints coincide or fall outside the grid.
        """
        if self.ENTRY == self.EXIT:
            raise ValueError("Entry and Exit coordinades cannot be the same")

        for coords in (self.ENTRY, self.EXIT):
            x, y = coords
            if x >= self.WIDTH or y >= self.HEIGHT:
                raise ValueError("Coordinates cannot be larger/equal to the maze's size")
            if x < 0 or y < 0:
                raise ValueError("Coordinates cannot be less than zero")

        return self
