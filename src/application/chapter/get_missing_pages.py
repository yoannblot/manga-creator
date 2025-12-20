"""Query handler for retrieving missing pages in a manga chapter."""

from dataclasses import dataclass
from typing import final

from domain.manga_chapter import MangaChapter
from domain.manga_chapter_repository import MangaChapterRepository


@dataclass(frozen=True)
@final
class Query:
    """Query to find missing pages in a manga chapter.

    Attributes:
        directory_path: Path to the directory containing the manga chapter.
    """

    directory_path: str


@dataclass(frozen=True)
@final
class QueryHandler:
    """Handler for executing queries to find missing pages.

    Attributes:
        repository: Repository to access chapter and page data.
    """

    repository: MangaChapterRepository

    def handle(self, query: Query) -> list[int]:
        """Execute the query and return missing page numbers.

        Args:
            query: Query containing the directory path to analyze.

        Returns:
            list[int]: List of missing page numbers in the chapter.
        """
        pages = self.repository.get_pages(query.directory_path)
        total_pages = max((page.number() for page in pages), default=0)
        chapter = MangaChapter(self.repository.get_chapter_number(query.directory_path), pages, total_pages)
        return chapter.get_missing_pages()
