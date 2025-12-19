from src.domain.MangaPage import MangaPage

def test_number_extracts_integer_from_filename():
    actual = MangaPage('0001.jpg')
    assert actual.number() == 1

def test_number_extracts_integer_from_filename_with_directories():
    actual = MangaPage('this/path/is/longer/0087.jpg')
    assert actual.number() == 87
