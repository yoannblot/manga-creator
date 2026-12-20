from typing import final

import pytest

from manga_creator.application.get_missing_pages import (
    GetMissingPagesQuery,
    GetMissingPagesQueryHandler,
)
from manga_creator.domain.manga_chapter_repository import InvalidChapterNumberError
from tests.test_doubles import FakeMangaChapterRepository


@final
class TestGetMissingPagesQueryHandler:
    sut: GetMissingPagesQueryHandler

    def setup_method(self) -> None:
        self.sut = GetMissingPagesQueryHandler(FakeMangaChapterRepository())

    def test_it_returns_an_empty_list_when_chapter_is_empty(self) -> None:
        actual = self.sut.handle(GetMissingPagesQuery('fake'))
        assert actual.missing_pages == []

    def test_it_rejects_a_directory_without_chapter_number(self) -> None:
        with pytest.raises(InvalidChapterNumberError):
            self.sut.handle(GetMissingPagesQuery('no-chapter-number'))

    def test_it_returns_a_missing_page(self) -> None:
        actual = self.sut.handle(GetMissingPagesQuery('missing-1'))
        assert actual.missing_pages == [1]

    def test_it_returns_several_missing_pages(self) -> None:
        actual = self.sut.handle(GetMissingPagesQuery('missing-all'))
        assert actual.missing_pages == [1, 2]
