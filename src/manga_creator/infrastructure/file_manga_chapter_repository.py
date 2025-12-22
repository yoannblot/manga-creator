"""File-based repository implementation for manga chapters."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import final, override

from manga_creator.domain.manga_chapter_repository import (
    InvalidChapterNumberError,
    MangaChapterRepository,
)
from manga_creator.domain.manga_page import InvalidFileNameError, MangaPage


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
        directory = Path(directory_path)
        if not directory.is_dir():
            return []

        pages: list[MangaPage] = []
        for image_path in sorted(directory.glob('*.jpg')):
            if image_path.is_file():
                try:
                    pages.append(MangaPage(self._parse_page_number(image_path.name)))
                except InvalidFileNameError as e:
                    print(f'Invalid file name {e.file_name}')
                    continue

        return pages

    @staticmethod
    def _parse_page_number(file_path: str) -> int:
        stem = Path(file_path).stem
        matches = re.findall(r'\d+', stem)
        if not matches:
            raise InvalidFileNameError(file_path)
        return int(matches[-1])
