"""Domain model for manga pages."""

from dataclasses import dataclass
from typing import final


@dataclass(frozen=True)
@final
class InvalidFileNameError(ValueError):
    """Exception raised when a page filename cannot be parsed as a number."""

    file_name: str


@dataclass(frozen=True)
@final
class MangaPage:
    """Immutable value object representing a manga page.

    Attributes:
        number: The page number
    """

    number: int
