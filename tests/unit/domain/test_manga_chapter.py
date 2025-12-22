from typing import final

from domain.manga_chapter import MangaChapter
from domain.manga_page import MangaPage


@final
class TestMangaChapter:
    @final
    class TestGetMissingPages:
        def test_it_returns_an_empty_list_when_chapter_is_empty(self):
            sut = MangaChapter(1, [], 0)
            assert sut.get_missing_pages() == []

        def test_it_returns_an_empty_list_when_chapter_is_complete(self):
            sut = MangaChapter(
                1,
                [MangaPage('path/001.jpg'), MangaPage('path/003.jpg'), MangaPage('path/002.jpg')],
                3,
            )
            assert sut.get_missing_pages() == []

        def test_it_returns_one_missing_page_number(self):
            sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg')], 3)
            assert sut.get_missing_pages() == [2]

        def test_it_returns_several_missing_page_numbers(self):
            sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg')], 5)
            assert sut.get_missing_pages() == [2, 4, 5]
