from typing import final

import pytest

from application.chapter.get_missing_pages import GetMissingPagesQueryHandler
from interface.console.get_missing_pages_command import GetMissingPagesCommand
from tests.test_doubles import FakeMangaChapterRepository


@final
class TestGetMissingPagesCommand:
    sut: GetMissingPagesCommand

    def setup_method(self) -> None:
        self.sut = GetMissingPagesCommand(GetMissingPagesQueryHandler(FakeMangaChapterRepository()))

    def test_it_exits_when_path_is_not_given(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['get_missing_pages_command'])
        assert exc_info.value.code == 1

    def test_it_prints_chapter_complete(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['get_missing_pages_command', 'fake_path'])
        captured = capsys.readouterr()
        assert 'chapter complete' in captured.out

    def test_it_prints_chapter_is_missing_1_page(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['get_missing_pages_command', 'missing-1'])
        captured = capsys.readouterr()
        assert 'chapter is missing pages: 1' in captured.out

    def test_it_prints_chapter_is_missing_2_pages(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['get_missing_pages_command', 'missing-all'])
        captured = capsys.readouterr()
        assert 'chapter is missing pages: 1, 2' in captured.out
