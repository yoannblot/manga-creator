from typing import final

from application.chapter.get_missing_pages import QueryHandler, Query
from tests.test_doubles import FakeMangaChapterRepository


@final
class TestQueryHandler:
    sut: QueryHandler

    def setup_method(self) -> None:
        self.sut = QueryHandler(FakeMangaChapterRepository())

    def test_it_returns_an_empty_list_when_chapter_is_empty(self) -> None:
        assert self.sut.handle(Query('fake')) == []

    def test_it_returns_a_missing_page(self) -> None:
        assert self.sut.handle(Query('missing-1')) == [1]

    def test_it_returns_several_missing_pages(self) -> None:
        assert self.sut.handle(Query('missing-all')) == [1, 2]
