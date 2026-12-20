"""Reading of a volume tree, on disk or inside an archive.

The layout is '<volume>/<chapter 12>/<page 003>.jpg', with an optional '<volume>/cover.jpg'.
Directory and file names must end with their number. Anything ambiguous is an error:
a wrong guess would silently shuffle pages.
"""

import re
from collections.abc import Iterator
from pathlib import Path
from zipfile import Path as ZipPath

from manga_creator.domain.chapter_source import UnreadableSourceError
from manga_creator.domain.cover_image import CoverImage
from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.manga_page import MangaPage
from manga_creator.domain.page_image import PageImage

type Tree = Path | ZipPath

IMAGE_EXTENSIONS = frozenset({'jpg', 'jpeg', 'png', 'webp'})
IGNORED_EXTENSIONS = frozenset({'db', 'ini', 'nfo', 'txt', 'xml'})


def get_tree_chapters(volume: Tree) -> list[MangaChapter]:
    """Get the chapters of a volume tree, in reading order."""
    return [
        MangaChapter(number, [MangaPage(page) for page in _find_pages(directory)])
        for number, directory in _find_chapters(volume).items()
    ]


def read_tree_images(volume: Tree) -> Iterator[PageImage]:
    """Read the page images of a volume tree one at a time, in reading order."""
    for chapter_number, directory in _find_chapters(volume).items():
        for page_number, path in _find_pages(directory).items():
            yield PageImage(chapter_number, page_number, _extension(path), path.read_bytes())


def read_tree_cover(volume: Tree) -> CoverImage | None:
    """Read the 'cover' image at the root of a volume tree, if any."""
    for path in sorted(_visible_entries(volume), key=str):
        if path.stem.lower() == 'cover' and _extension(path) in IMAGE_EXTENSIONS:
            return CoverImage(_extension(path), path.read_bytes())
    return None


def _find_chapters(volume: Tree) -> dict[int, Tree]:
    return _index_by_number([path for path in _visible_entries(volume) if path.is_dir()])


def _find_pages(chapter: Tree) -> dict[int, Tree]:
    pages = [path for path in _visible_entries(chapter) if _extension(path) not in IGNORED_EXTENSIONS]
    for path in pages:
        # Skipping it would silently lose a page when it is the last one of the chapter
        if _extension(path) not in IMAGE_EXTENSIONS:
            raise UnreadableSourceError(str(path), 'unsupported page format')
    return _index_by_number(pages)


def _visible_entries(directory: Tree) -> list[Tree]:
    """List entries, without hidden ones nor the '__MACOSX' directory of macOS archives."""
    return [path for path in directory.iterdir() if not path.name.startswith(('.', '__MACOSX'))]


def _extension(path: Tree) -> str:
    return path.suffix.removeprefix('.').lower()


def _index_by_number(paths: list[Tree]) -> dict[int, Tree]:
    """Index paths by their trailing number, in increasing order."""
    indexed: dict[int, Tree] = {}
    for path in sorted(paths, key=str):
        number = _trailing_number(path)
        if number in indexed:
            raise UnreadableSourceError(str(path), f'same number as {indexed[number].name}')
        indexed[number] = path
    return dict(sorted(indexed.items()))


def _trailing_number(path: Tree) -> int:
    """Read the number ending a name; '10.5' is rejected rather than read as 5."""
    name = path.name if path.is_dir() else path.stem
    match = re.search(r'(?<![\d.,])[0-9]+$', name)
    if match is None:
        raise UnreadableSourceError(str(path), 'name must end with a whole number')
    return int(match.group())
