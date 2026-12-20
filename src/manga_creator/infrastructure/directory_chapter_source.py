"""Chapter source reading one sub-directory per chapter."""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import final, override

from manga_creator.domain.chapter_source import ChapterSource, UnreadableSourceError
from manga_creator.domain.cover_image import CoverImage
from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.page_image import PageImage
from manga_creator.infrastructure.chapter_tree import get_tree_chapters, read_tree_cover, read_tree_images


@dataclass(frozen=True)
@final
class DirectoryChapterSource(ChapterSource):
    """Read a volume from a directory, laid out as described in 'chapter_tree'."""

    @override
    def supports(self, location: str) -> bool:
        return Path(location).is_dir()

    @override
    def get_chapters(self, location: str) -> list[MangaChapter]:
        return get_tree_chapters(_open(location))

    @override
    def read_images(self, location: str) -> Iterator[PageImage]:
        return read_tree_images(_open(location))

    @override
    def read_cover(self, location: str) -> CoverImage | None:
        return read_tree_cover(_open(location))


def _open(location: str) -> Path:
    volume = Path(location)
    if not volume.is_dir():
        raise UnreadableSourceError(location, 'not a directory')
    return volume
