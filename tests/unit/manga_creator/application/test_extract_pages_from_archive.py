from pathlib import Path
from typing import final
from unittest.mock import MagicMock

import pytest

from manga_creator.application.extract_pages_from_archive import (
    ExtractPagesFromArchiveCommand,
    ExtractPagesFromArchiveCommandHandler,
)
from manga_creator.domain.archive_extractor_repository import ArchiveExtractorRepository, ExtractedImage
from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
from manga_creator.domain.file_repository import FileRepository
from manga_creator.infrastructure.path_file_repository import PathFileRepository
from tests.test_doubles import FAKE_ARCHIVE_PREFIX, FakeArchiveExtractorRepository


@final
class TestExtractPagesFromArchiveCommandHandler:
    sut: ExtractPagesFromArchiveCommandHandler
    file_repository: MagicMock = MagicMock(spec=FileRepository)

    def setup_method(self) -> None:
        self.sut = ExtractPagesFromArchiveCommandHandler(
            ArchiveExtractorStrategy([FakeArchiveExtractorRepository()]),
            self.file_repository,
        )

    def test_it_extracts_next_to_a_real_archive_file(self, tmp_path: Path) -> None:
        archive = tmp_path / 'chapter.cbz'
        _ = archive.write_bytes(b'archive')
        extractor = MagicMock(spec=ArchiveExtractorRepository)
        extractor.supports.return_value = True
        extractor.extract_images.return_value = [ExtractedImage(b'image', 1)]
        sut = ExtractPagesFromArchiveCommandHandler(ArchiveExtractorStrategy([extractor]), PathFileRepository())

        sut.handle(ExtractPagesFromArchiveCommand(str(archive)))

        assert (tmp_path / 'chapter' / '001.jpg').read_bytes() == b'image'
        assert archive.read_bytes() == b'archive'

    def test_it_creates_a_directory(self) -> None:
        self.sut.handle(ExtractPagesFromArchiveCommand(FAKE_ARCHIVE_PREFIX + '1.cbz'))
        self.file_repository.create_directory.assert_called_with(FAKE_ARCHIVE_PREFIX + '1')

    def test_it_prints_the_number_of_extracted_images(self, capsys: pytest.CaptureFixture[str]) -> None:
        archive_path = FAKE_ARCHIVE_PREFIX + '3.cbz'
        self.sut.handle(ExtractPagesFromArchiveCommand(archive_path))
        assert capsys.readouterr().out == f'3 images extracted from {archive_path}\n'

    def test_it_creates_one_image(self) -> None:
        directory: str = FAKE_ARCHIVE_PREFIX + '1'
        self.sut.handle(ExtractPagesFromArchiveCommand(f'{directory}.cbz'))
        self._assert_image_was_created(directory, 1)

    def test_it_creates_multiple_images(self) -> None:
        directory: str = FAKE_ARCHIVE_PREFIX + '3'
        self.sut.handle(ExtractPagesFromArchiveCommand(f'{directory}.cbz'))
        self._assert_image_was_created(directory, 1)
        self._assert_image_was_created(directory, 2)
        self._assert_image_was_created(directory, 3)

    def _assert_image_was_created(self, directory: str, image_number: int) -> None:
        image_path: str = f'{directory}/00{image_number}.jpg'
        self.file_repository.create_file.assert_any_call(image_path, b'')
