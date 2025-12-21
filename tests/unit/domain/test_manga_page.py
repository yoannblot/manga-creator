from typing import final

import pytest

from domain.manga_page import InvalidFileNameError, MangaPage


@final
class TestMangaPage:
    def test_number_extracts_integer_from_filename(self):
        sut = MangaPage('0001.jpg')
        assert sut.number() == 1

    def test_number_extracts_integer_from_filename_with_directories(self):
        sut = MangaPage('this/path/is/longer/0087.jpg')
        assert sut.number() == 87

    def test_number_extracts_integer_from_filename_with_chapter(self):
        sut = MangaPage('path/with/chapter/025-002.jpg')
        assert sut.number() == 2

    def test_number_extracts_integer_from_filename_with_underscore(self):
        sut = MangaPage('path/with/chapter/025_012.jpg')
        assert sut.number() == 12

    def test_number_throws_exception_from_invalid_filename(self):
        with pytest.raises(InvalidFileNameError):
            MangaPage('this/path/is/longer/not-integer.jpg').number()
