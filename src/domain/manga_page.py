from dataclasses import dataclass
from pathlib import Path


class InvalidFileNameException(Exception):
    pass


@dataclass(frozen=True)
class MangaPage:
    filename: str

    def number(self) -> int:
        try:
            return int(Path(self.filename).stem)
        except ValueError:
            raise InvalidFileNameException()
