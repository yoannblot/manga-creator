from domain.manga_chapter import MangaChapter
from domain.manga_page import MangaPage


def test_it_is_complete_with_no_page():
    sut = MangaChapter(1, [], 0)
    assert sut.is_complete() is True

def test_it_is_complete_with_one_page():
    sut = MangaChapter(1, [MangaPage('1.jpg')], 1)
    assert sut.is_complete() is True

def test_it_is_not_complete_when_page_count_is_less_than_total():
    sut = MangaChapter(1, [MangaPage('1.jpg')], 2)
    assert sut.is_complete() is False

def test_it_is_complete_with_all_pages():
    sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/002.jpg'), MangaPage('path/003.jpg')], 3)
    assert sut.is_complete() is True

def test_it_is_complete_with_all_pages_in_random_order():
    actual = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg'), MangaPage('path/002.jpg')], 3)
    assert actual.is_complete() is True

def test_it_is_not_complete_when_a_page_is_invalid():
    sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/fake.jpg')], 2)
    assert sut.is_complete() is False

def test_it_is_not_complete_when_one_page_is_missing():
    sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg'), MangaPage('path/002.jpg')], 4)
    assert sut.is_complete() is False

def test_it_returns_an_empty_list_when_chapter_is_empty():
    sut = MangaChapter(1, [], 0)
    assert sut.get_missing_pages() == []

def test_it_returns_an_empty_list_when_chapter_is_complete():
    sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg'), MangaPage('path/002.jpg')], 3)
    assert sut.get_missing_pages() == []

def test_it_returns_one_missing_page_number():
    sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg')], 3)
    assert sut.get_missing_pages() == [2]

def test_it_returns_several_missing_page_numbers():
    sut = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg')], 5)
    assert sut.get_missing_pages() == [2, 4, 5]
