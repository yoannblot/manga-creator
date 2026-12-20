"""Chapter source reading one sub-directory per chapter."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import final, override

from manga_creator.domain.chapter_source import ChapterSource, UnreadableSourceError
from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.manga_page import MangaPage
from manga_creator.domain.page_image import PageImage

IMAGE_EXTENSIONS = frozenset({'jpg', 'jpeg', 'png', 'webp'})
IGNORED_EXTENSIONS = frozenset({'db', 'ini', 'nfo', 'txt', 'xml'})


@dataclass(frozen=True)
@final
class DirectoryChapterSource(ChapterSource):
    """Read a volume laid out as '<volume>/<chapter 12>/<page 003>.jpg'.

    Directory and file names must end with their number. Anything ambiguous is an error:
    a wrong guess would silently shuffle pages.
    """

    @override
    def get_chapters(self, location: str) -> list[MangaChapter]:
        return [
            MangaChapter(number, [MangaPage(page) for page in _find_pages(directory)])
            for number, directory in _find_chapters(location).items()
        ]

    @override
    def read_images(self, location: str) -> Iterator[PageImage]:
        for chapter_number, directory in _find_chapters(location).items():
            for page_number, path in _find_pages(directory).items():
                yield PageImage(chapter_number, page_number, _extension(path), path.read_bytes())


def _find_chapters(location: str) -> dict[int, Path]:
    volume = Path(location)
    if not volume.is_dir():
        raise UnreadableSourceError(location, 'not a directory')
    return _index_by_number([path for path in _visible_entries(volume) if path.is_dir()])


def _find_pages(chapter: Path) -> dict[int, Path]:
    pages = [path for path in _visible_entries(chapter) if _extension(path) not in IGNORED_EXTENSIONS]
    for path in pages:
        # Skipping it would silently lose a page when it is the last one of the chapter
        if _extension(path) not in IMAGE_EXTENSIONS:
            raise UnreadableSourceError(str(path), 'unsupported page format')
    return _index_by_number(pages)


def _visible_entries(directory: Path) -> list[Path]:
    """List entries, without hidden ones nor the '__MACOSX' directory of macOS archives."""
    return [path for path in directory.iterdir() if not path.name.startswith(('.', '__MACOSX'))]


def _extension(path: Path) -> str:
    return path.suffix.removeprefix('.').lower()


def _index_by_number(paths: list[Path]) -> dict[int, Path]:
    """Index paths by their trailing number, in increasing order."""
    indexed: dict[int, Path] = {}
    for path in sorted(paths):
        number = _trailing_number(path)
        if number in indexed:
            raise UnreadableSourceError(str(path), f'same number as {indexed[number].name}')
        indexed[number] = path
    return dict(sorted(indexed.items()))


def _trailing_number(path: Path) -> int:
    """Read the number ending a name; '10.5' is rejected rather than read as 5."""
    name = path.name if path.is_dir() else path.stem
    match = re.search(r'(?<![\d.,])[0-9]+$', name)
    if match is None:
        raise UnreadableSourceError(str(path), 'name must end with a whole number')
    return int(match.group())
