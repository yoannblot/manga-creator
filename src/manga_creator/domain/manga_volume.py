"""Domain model for manga volumes."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import final, override

from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.manga_page import MangaPage


def safe_file_name(name: str) -> str:
    """Replace the characters that file systems refuse in names."""
    return re.sub(r'[/\\:*?"<>|]', '-', name)


@dataclass(frozen=True)
@final
class IncompleteVolumeError(ValueError):
    """Exception raised when a volume lacks chapters or pages.

    Attributes:
        problems: One readable sentence per problem found.
    """

    problems: tuple[str, ...]

    @override
    def __str__(self) -> str:
        return '\n'.join(self.problems)


@dataclass(frozen=True)
@final
class MangaVolume:
    """Immutable value object representing a manga volume.

    Attributes:
        series: Name of the manga series.
        number: The volume number.
        chapters: Chapters of the volume.
    """

    series: str
    number: int
    chapters: tuple[MangaChapter, ...]

    def title(self) -> str:
        """Get the display title, such as 'One Piece - Tome 01'."""
        return f'{self.series} - Tome {self.number:02d}'

    def directory_name(self) -> str:
        """Get the name of the volume directory, such as 'One Piece - T106'."""
        return safe_file_name(f'{self.series} - T{self.number:02d}')

    def manifest_name(self) -> str:
        """Get the name of the manifest file, such as 'one-piece-t106.json'."""
        slug = '-'.join(re.findall(r'[^\W_]+', self.series.lower()))
        return f'{slug}-t{self.number:02d}.json'

    def page_count(self) -> int:
        """Count the pages of all chapters."""
        return sum(len(chapter.pages) for chapter in self.chapters)

    def find_pages_missing_from(self, existing: Iterable[MangaChapter]) -> dict[int, list[int]]:
        """Find the pages of this volume that a copy of it lacks.

        Args:
            existing: The chapters of the copy.

        Returns:
            Missing page numbers by chapter number, without the complete chapters.
        """
        existing_pages = {(chapter.number, page.number) for chapter in existing for page in chapter.pages}
        return {
            chapter.number: missing
            for chapter in self.chapters
            if (
                missing := [
                    page.number for page in chapter.pages if (chapter.number, page.number) not in existing_pages
                ]
            )
        }

    def merged_with(self, existing: Iterable[MangaChapter]) -> MangaVolume:
        """Get this volume completed with the chapters and pages of a copy of it.

        Args:
            existing: The chapters of the copy.
        """
        pages: dict[int, set[int]] = {}
        for chapter in (*self.chapters, *existing):
            pages.setdefault(chapter.number, set()).update(page.number for page in chapter.pages)
        chapters = tuple(
            MangaChapter(number, [MangaPage(page) for page in sorted(pages[number])]) for number in sorted(pages)
        )
        return MangaVolume(self.series, self.number, chapters)

    def ensure_complete(self) -> None:
        """Check that no chapter and no page is missing.

        Raises:
            IncompleteVolumeError: If the volume is empty, or lacks a chapter or a page.
        """
        problems = (*self._find_missing_chapters(), *self._find_chapters_with_missing_pages())
        if problems:
            raise IncompleteVolumeError(problems)

    def _find_missing_chapters(self) -> list[str]:
        if not self.chapters:
            return ['no chapter found']

        available = {chapter.number for chapter in self.chapters}
        expected = range(min(available), max(available) + 1)
        return [f'chapter {number} is missing' for number in expected if number not in available]

    def _find_chapters_with_missing_pages(self) -> list[str]:
        problems: list[str] = []
        for chapter in self.chapters:
            missing_pages = ', '.join(str(page) for page in chapter.get_missing_pages())
            if not chapter.pages:
                problems.append(f'chapter {chapter.number} is empty')
            elif missing_pages:
                problems.append(f'chapter {chapter.number} is missing pages: {missing_pages}')
        return problems
