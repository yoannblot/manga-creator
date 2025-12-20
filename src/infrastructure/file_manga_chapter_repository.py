import re
from pathlib import Path
from typing import override

from domain.manga_chapter_repository import InvalidChapterNumberError
from domain.manga_chapter_repository import MangaChapterRepository
from domain.manga_page import MangaPage


class FileMangaChapterRepository(MangaChapterRepository):
    @override
    def get_chapter_number(self, directory_path: str) -> int:
        directory_name: str = Path(directory_path).name
        match = re.search(r'\d+$', directory_name)
        if match is None:
            raise InvalidChapterNumberError(directory_name)
        return int(match.group())

    @override
    def get_pages(self, directory_path: str) -> list[MangaPage]:
        """Load manga pages from a directory."""
        pages: list[MangaPage] = []
        for file_path in sorted(Path(directory_path).glob('*')):
            if file_path.is_file():
                pages.append(MangaPage(file_path.name))
        return pages
