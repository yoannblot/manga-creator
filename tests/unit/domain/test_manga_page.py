from typing import final

import pytest
from domain.manga_page import InvalidFileNameException
from domain.manga_page import MangaPage


@final
class TestMangaPage:
    def test_number_extracts_integer_from_filename(self):
        sut = MangaPage('0001.jpg')
        assert sut.number() == 1

    def test_number_extracts_integer_from_filename_with_directories(self):
        sut = MangaPage('this/path/is/longer/0087.jpg')
        assert sut.number() == 87

    def test_number_throws_exception_from_invalid_filename(self):
        with pytest.raises(InvalidFileNameException):
            MangaPage('this/path/is/longer/not-integer.jpg').number()
