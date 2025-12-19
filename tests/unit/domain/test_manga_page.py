import pytest
from src.domain.manga_page import InvalidFileNameException
from src.domain.manga_page import MangaPage

def test_number_extracts_integer_from_filename():
    actual = MangaPage('0001.jpg')
    assert actual.number() == 1

def test_number_extracts_integer_from_filename_with_directories():
    actual = MangaPage('this/path/is/longer/0087.jpg')
    assert actual.number() == 87

def test_number_throws_exception_from_invalid_filename():
    with pytest.raises(InvalidFileNameException):
        MangaPage('this/path/is/longer/not-integer.jpg').number()
