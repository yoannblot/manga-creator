"""Domain model for manga volumes."""

from dataclasses import dataclass
from typing import final, override

from manga_creator.domain.manga_chapter import MangaChapter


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
