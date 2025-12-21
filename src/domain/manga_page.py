"""Domain model for manga pages."""

import re
from dataclasses import dataclass
from pathlib import Path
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

    A page is identified by its filename, which should contain the page number
    in its stem (filename without extension).

    Attributes:
        filename: The name of the page file.
    """

    filename: str

    def number(self) -> int:
        """Extract and return the page number from file path.

        Returns:
          int: page number.

        Raises:
          InvalidFileNameException: If invalid filename that cannot be parsed as an integer.
        """
        stem = Path(self.filename).stem
        matches = re.findall(r'\d+', stem)
        if not matches:
            raise InvalidFileNameError(self.filename)
        return int(matches[-1])
