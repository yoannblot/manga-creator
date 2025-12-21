"""File-based repository implementation for manga chapters."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import final, override

from domain.manga_chapter_repository import (
    InvalidChapterNumberError,
    MangaChapterRepository,
)
from domain.manga_page import MangaPage


@dataclass(frozen=True)
@final
class FileMangaChapterRepository(MangaChapterRepository):
    """Repository implementation that retrieves manga chapters from the filesystem.

    Reads chapter numbers from directory names and pages from files within
    those directories.
    """

    @override
    def get_chapter_number(self, directory_path: str) -> int:
        """Extract chapter number from the directory name.

        Looks for digits at the end of the directory name and returns the
        numeric value found.

        Args:
            directory_path: Path to the chapter directory.

        Returns:
            int: The chapter number extracted from the directory name.

        Raises:
            InvalidChapterNumberError: If no digits are found at the end
                of the directory name.
        """
        directory_name: str = Path(directory_path).name
        match = re.search(r'\d+$', directory_name)
        if match is None:
            raise InvalidChapterNumberError(directory_name)
        return int(match.group())

    @override
    def get_pages(self, directory_path: str) -> list[MangaPage]:
        """Load manga pages from a directory."""
        directory = Path(directory_path)
        if not directory.is_dir():
            return []

        return [MangaPage(file_path.name) for file_path in sorted(directory.glob('*.jpg')) if file_path.is_file()]
