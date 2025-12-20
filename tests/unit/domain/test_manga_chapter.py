from domain.manga_chapter import MangaChapter
from domain.manga_page import MangaPage


def test_it_is_complete_with_no_page():
    actual = MangaChapter(1, [], 0)
    assert actual.is_complete() is True

def test_it_is_complete_with_one_page():
    actual = MangaChapter(1, [MangaPage('1.jpg')], 1)
    assert actual.is_complete() is True

def test_it_is_not_complete_when_page_count_is_less_than_total():
    actual = MangaChapter(1, [MangaPage('1.jpg')], 2)
    assert actual.is_complete() is False

def test_it_is_complete_with_all_pages():
    actual = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/002.jpg'), MangaPage('path/003.jpg')], 3)
    assert actual.is_complete() is True

def test_it_is_complete_with_all_pages_in_random_order():
    actual = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg'), MangaPage('path/002.jpg')], 3)
    assert actual.is_complete() is True

def test_it_is_not_complete_when_a_page_is_invalid():
    actual = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/fake.jpg')], 2)
    assert actual.is_complete() is False

def test_it_is_not_complete_when_one_page_is_missing():
    actual = MangaChapter(1, [MangaPage('path/001.jpg'), MangaPage('path/003.jpg'), MangaPage('path/002.jpg')], 4)
    assert actual.is_complete() is False
