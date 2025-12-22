from typing import final, override

from domain.archive_extractor_repository import ArchiveExtractorRepository, ExtractedImage
from domain.manga_chapter_repository import MangaChapterRepository
from domain.manga_page import MangaPage

FAKE_ARCHIVE_PREFIX: str = 'fake-'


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


@final
class FakeArchiveExtractorRepository(ArchiveExtractorRepository):
    @override
    def supports(self, archive_path: str) -> bool:
        return archive_path.startswith(FAKE_ARCHIVE_PREFIX)

    @override
    def extract_images(self, archive_path: str) -> list[ExtractedImage]:
        amount: int = int(archive_path.replace(FAKE_ARCHIVE_PREFIX, ''))
        return [ExtractedImage(b'', count + 1) for count in range(amount)]
