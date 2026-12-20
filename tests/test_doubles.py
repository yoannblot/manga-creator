from pathlib import Path
from typing import final, override

from manga_creator.domain.archive_extractor_repository import (
    ArchiveExtractorRepository,
    ExtractedImage,
)
from manga_creator.domain.manga_chapter_repository import InvalidChapterNumberError, MangaChapterRepository
from manga_creator.domain.manga_page import MangaPage

PROJECT_ROOT = Path(__file__).parent.parent
FAKE_ARCHIVE_PREFIX: str = str(PROJECT_ROOT / 'tmp' / 'fake-')


@final
class FakeMangaChapterRepository(MangaChapterRepository):
    @override
    def get_chapter_number(self, directory_path: str) -> int:
        if directory_path == 'no-chapter-number':
            raise InvalidChapterNumberError(directory_path)
        return 1

    @override
    def get_pages(self, directory_path: str) -> list[MangaPage]:
        if directory_path == 'missing-1':
            return [MangaPage(2), MangaPage(3)]

        if directory_path == 'missing-all':
            return [MangaPage(3)]

        return [MangaPage(1), MangaPage(2), MangaPage(3)]


@final
class FakeArchiveExtractorRepository(ArchiveExtractorRepository):
    @override
    def supports(self, archive_path: str) -> bool:
        return archive_path.startswith(FAKE_ARCHIVE_PREFIX)

    @override
    def extract_images(self, archive_path: str) -> list[ExtractedImage]:
        amount: int = int(Path(archive_path.removeprefix(FAKE_ARCHIVE_PREFIX)).stem)
        return [ExtractedImage(b'', count + 1) for count in range(amount)]
