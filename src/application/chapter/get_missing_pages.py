from dataclasses import dataclass
from typing import final

from domain.manga_chapter import MangaChapter
from domain.manga_chapter_repository import MangaChapterRepository


@dataclass(frozen=True)
@final
class Query:
    directory_path: str


@dataclass(frozen=True)
@final
class QueryHandler:
    repository: MangaChapterRepository

    def handle(self, query: Query) -> list[int]:
        pages = self.repository.get_pages(query.directory_path)
        total_pages = max((page.number() for page in pages), default=0)
        chapter = MangaChapter(
            self.repository.get_chapter_number(query.directory_path),
            pages,
            total_pages,
        )
        return chapter.get_missing_pages()
