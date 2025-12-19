from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MangaPage:
    filename: str

    def number(self) -> int:
        name_without_extension = Path(self.filename).stem
        return int(name_without_extension)
