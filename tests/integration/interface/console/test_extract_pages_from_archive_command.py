from typing import final

import pytest

from interface.console.extract_pages_from_archive_command import ExtractPagesFromArchiveConsoleCommand
from tests.di.test_container import TestContainer
from tests.test_doubles import FAKE_ARCHIVE_PREFIX


@final
class TestExtractPagesFromArchiveConsoleCommand:
    sut: ExtractPagesFromArchiveConsoleCommand

    def setup_method(self) -> None:
        container = TestContainer()
        handler = container.extract_pages_command_handler()
        self.sut = ExtractPagesFromArchiveConsoleCommand(handler)

    def test_it_exits_when_path_is_not_given(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['command'])
        assert exc_info.value.code == 1

    def test_it_exits_when_file_does_not_exist(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['command', 'invalid_path'])
        assert exc_info.value.code == 1

    def test_it_extracts_one_page(self, capsys: pytest.CaptureFixture[str]) -> None:
        fixture_path = FAKE_ARCHIVE_PREFIX + '1'
        self.sut(['command', fixture_path])
        captured = capsys.readouterr()
        assert '1 images extracted' in captured.out

    def test_it_extracts_many_pages(self, capsys: pytest.CaptureFixture[str]) -> None:
        fixture_path = FAKE_ARCHIVE_PREFIX + '3'
        self.sut(['command', fixture_path])
        captured = capsys.readouterr()
        assert '3 images extracted' in captured.out
