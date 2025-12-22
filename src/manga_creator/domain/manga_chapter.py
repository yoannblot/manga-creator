"""Domain model for manga chapters."""

from dataclasses import dataclass
from typing import final

from manga_creator.domain.manga_page import MangaPage


@dataclass(frozen=True)
@final
class MangaChapter:
    """Immutable value object representing a manga chapter.

    A chapter contains multiple pages identified by their filenames and tracks
    the total number of pages in the chapter to detect missing pages.

    Attributes:
        number: The chapter number identifier.
        pages: List of pages in the chapter.
    """

    number: int
    pages: list[MangaPage]

    def get_missing_pages(self) -> list[int]:
        """Get the list of missing page numbers in the chapter.

        Returns the page numbers that are expected (from 1 to total_pages)
        but not present in the chapter's pages.

        Returns:
            list[int]: A list of missing page numbers, empty if chapter is
                complete or total_pages is 0.

        Raises:
            InvalidFileNameException: If any page has an invalid filename
                that cannot be parsed as an integer.
        """
        max_page = self._get_max_page_number()
        if max_page == 0:
            return []

        expected_page_numbers: list[int] = list(range(1, max_page + 1))
        available_page_numbers: list[int] = sorted(page.number for page in self.pages)

        return [page for page in expected_page_numbers if page not in available_page_numbers]

    def _get_max_page_number(self) -> int:
        if not self.pages:
            return 0
        return max(page.number for page in self.pages)
