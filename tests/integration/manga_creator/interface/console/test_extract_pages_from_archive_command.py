from pathlib import Path
from typing import final

import pytest

from manga_creator.interface.console.extract_pages_from_archive_command import (
    ExtractPagesFromArchiveConsoleCommand,
)
from tests.di import create_test_container
from tests.test_doubles import FAKE_ARCHIVE_PREFIX


@final
class TestExtractPagesFromArchiveConsoleCommand:
    sut: ExtractPagesFromArchiveConsoleCommand

    @classmethod
    def teardown_class(cls) -> None:
        """Remove all temporary fake archive directories created during tests."""
        tmp_dir = Path(FAKE_ARCHIVE_PREFIX).parent
        for fake_archive in tmp_dir.glob('fake-*'):
            if fake_archive.is_dir():
                for image in fake_archive.glob('*'):
                    image.unlink()
                fake_archive.rmdir()

    def setup_method(self) -> None:
        container = create_test_container()
        self.sut = container.get(ExtractPagesFromArchiveConsoleCommand)

    def test_it_returns_right_console_name(self) -> None:
        assert ExtractPagesFromArchiveConsoleCommand.name == 'extract-pages'

    def test_it_exits_when_path_is_not_given(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['python', 'command'])
        assert exc_info.value.code == 1

    def test_it_exits_when_file_does_not_exist(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['python', 'command', 'invalid_path'])
        assert exc_info.value.code == 1

    def test_it_extracts_one_page(self) -> None:
        self.sut(['python', 'command', (FAKE_ARCHIVE_PREFIX + '1.cbz')])
        image_path = Path(f'{FAKE_ARCHIVE_PREFIX}1/001.jpg')
        assert image_path.is_file()

    def test_it_extracts_many_pages(self) -> None:
        self.sut(['python', 'command', (FAKE_ARCHIVE_PREFIX + '3.cbz')])
        for page in range(1, 3):
            image_path = Path(f'{FAKE_ARCHIVE_PREFIX}3/00{page}.jpg')
            assert image_path.is_file()
