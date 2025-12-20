from dataclasses import dataclass
from pathlib import Path
from typing import final


@dataclass(frozen=True)
@final
class InvalidFileNameException(ValueError):
    pass


@dataclass(frozen=True)
@final
class MangaPage:
    filename: str

    def number(self) -> int:
        """Extract and return the page number from file path.

        Returns:
          int: page number.

        Raises:
          InvalidFileNameException: If invalid filename that cannot be parsed as an integer.
        """
        try:
            return int(Path(self.filename).stem)
        except ValueError:
            raise InvalidFileNameException()
