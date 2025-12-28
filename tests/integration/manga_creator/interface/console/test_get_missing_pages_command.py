from __future__ import annotations

from typing import final

import pytest

from manga_creator.interface.console.get_missing_pages_command import (
    GetMissingPagesConsoleCommand,
)
from tests.di import create_test_container


@final
class TestGetMissingPagesConsoleCommand:
    sut: GetMissingPagesConsoleCommand

    def setup_method(self) -> None:
        container = create_test_container()
        self.sut = container.get(GetMissingPagesConsoleCommand)

    def test_it_returns_right_console_name(self) -> None:
        assert GetMissingPagesConsoleCommand.name == 'missing-pages'

    def test_it_exits_when_path_is_not_given(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(
                [
                    'python',
                    'command',
                ]
            )
        assert exc_info.value.code == 1

    def test_it_prints_chapter_complete(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['python', 'command', 'fake_path'])
        captured = capsys.readouterr()
        assert 'chapter complete' in captured.out

    def test_it_prints_chapter_is_missing_1_page(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['python', 'command', 'missing-1'])
        captured = capsys.readouterr()
        assert 'chapter is missing pages: 1' in captured.out

    def test_it_prints_chapter_is_missing_2_pages(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['python', 'command', 'missing-all'])
        captured = capsys.readouterr()
        assert 'chapter is missing pages: 1, 2' in captured.out
