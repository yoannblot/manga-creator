from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final, override

from domain.manga_page import MangaPage


@dataclass(frozen=True)
@final
class InvalidChapterNumberError(ValueError):
    directory_name: str

    @override
    def __str__(self) -> str:
        return f'No chapter number found in directory: {self.directory_name}'


class MangaChapterRepository(ABC):
    @abstractmethod
    def get_chapter_number(self, directory_path: str) -> int: ...

    @abstractmethod
    def get_pages(self, directory_path: str) -> list[MangaPage]: ...
