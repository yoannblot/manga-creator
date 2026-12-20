"""Chapter source reading a CBZ archive with one directory per chapter."""

import zlib
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import final, override
from zipfile import BadZipFile, ZipFile, is_zipfile
from zipfile import Path as ZipPath

from manga_creator.domain.chapter_source import ChapterSource, UnreadableSourceError
from manga_creator.domain.cover_image import CoverImage
from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.page_image import PageImage
from manga_creator.infrastructure.chapter_tree import get_tree_chapters, read_tree_cover, read_tree_images


@dataclass(frozen=True)
@final
class CbzChapterSource(ChapterSource):
    """Read a volume from a CBZ or ZIP archive, laid out as described in 'chapter_tree'."""

    @override
    def supports(self, location: str) -> bool:
        return is_zipfile(location)

    @override
    def get_chapters(self, location: str) -> list[MangaChapter]:
        with _open(location) as volume:
            return get_tree_chapters(volume)

    @override
    def read_images(self, location: str) -> Iterator[PageImage]:
        with _open(location) as volume:
            yield from read_tree_images(volume)

    @override
    def read_cover(self, location: str) -> CoverImage | None:
        with _open(location) as volume:
            return read_tree_cover(volume)


@contextmanager
def _open(location: str) -> Generator[ZipPath]:
    try:
        with ZipFile(location) as archive:
            yield ZipPath(archive)
    # RuntimeError: encrypted archive, or unsupported compression
    except (BadZipFile, zlib.error, RuntimeError) as error:
        raise UnreadableSourceError(location, f'unreadable archive ({error})') from error
