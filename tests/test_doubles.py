from typing import final, override

from domain.manga_chapter_repository import MangaChapterRepository
from domain.manga_page import MangaPage


@final
class FakeMangaChapterRepository(MangaChapterRepository):
    @override
    def get_chapter_number(self, directory_path: str) -> int:
        return 1

    @override
    def get_pages(self, directory_path: str) -> list[MangaPage]:
        if directory_path == 'missing-1':
            return [MangaPage('2.jpg'), MangaPage('3.jpg')]

        if directory_path == 'missing-all':
            return [MangaPage('3.jpg')]

        return [MangaPage('1.jpg'), MangaPage('2.jpg'), MangaPage('3.jpg')]
