"""Domain model for manga chapters."""

from dataclasses import dataclass
from typing import final

from domain.manga_page import InvalidFileNameError, MangaPage


@dataclass(frozen=True)
@final
class MangaChapter:
    """Immutable value object representing a manga chapter.

    A chapter contains multiple pages identified by their filenames and tracks
    the total number of pages in the chapter to detect missing pages.

    Attributes:
        number: The chapter number identifier.
        pages: List of pages in the chapter.
        total_pages: Expected total number of pages in the chapter.
    """

    number: int
    pages: list[MangaPage]
    total_pages: int

    def is_complete(self) -> bool:
        """Check if the chapter contains all expected pages in correct order.

        A chapter is considered complete if it contains all pages numbered
        sequentially from 1 to total_pages, or if total_pages is 0 (empty chapter).
        Returns False if any page has an invalid filename.

        Returns:
            bool: True if the chapter is complete, False otherwise.
        """
        if self.total_pages == 0:
            return True

        try:
            return self._get_page_numbers() == list(range(1, self.total_pages + 1))
        except InvalidFileNameError:
            return False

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
        if self.total_pages == 0:
            return []

        expected_page_numbers: list[int] = list(range(1, self.total_pages + 1))
        available_page_numbers: list[int] = self._get_page_numbers()

        return [page for page in expected_page_numbers if page not in available_page_numbers]

    def _get_page_numbers(self) -> list[int]:
        """Extract and return sorted page numbers from the chapter pages.

        Returns:
          list[int]: A sorted list of page numbers.

        Raises:
          InvalidFileNameException: If any page has an invalid filename
              that cannot be parsed as an integer.
        """
        return sorted(page.number() for page in self.pages)
