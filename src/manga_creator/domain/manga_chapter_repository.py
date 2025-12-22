"""Repository interface for manga chapter operations."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final, override

from manga_creator.domain.manga_page import MangaPage


@dataclass(frozen=True)
@final
class InvalidChapterNumberError(ValueError):
    """Exception raised when a chapter number cannot be extracted from a directory.

    Attributes:
        directory_name: The directory name that couldn't be parsed.
    """

    directory_name: str

    @override
    def __str__(self) -> str:
        return f'No chapter number found in directory: {self.directory_name}'


class MangaChapterRepository(ABC):
    """Abstract repository interface for accessing manga chapter data.

    Defines the contract for retrieving chapter numbers and pages from storage.
    """

    @abstractmethod
    def get_chapter_number(self, directory_path: str) -> int:
        """Extract the chapter number from a directory path.

        Args:
            directory_path: Path to the chapter directory.

        Returns:
            int: The chapter number.

        Raises:
            InvalidChapterNumberError: If the chapter number cannot be extracted.
        """
        ...

    @abstractmethod
    def get_pages(self, directory_path: str) -> list[MangaPage]:
        """Get all pages from a chapter directory.

        Args:
            directory_path: Path to the chapter directory.

        Returns:
            list[MangaPage]: List of pages in the chapter.
        """
        ...
