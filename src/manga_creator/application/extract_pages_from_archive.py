"""Command handler for extracting pages from archive files."""

from __future__ import annotations

from dataclasses import dataclass
from os.path import splitext
from typing import TYPE_CHECKING, final, override

from manga_creator.application.common.command import Command, CommandHandler

if TYPE_CHECKING:
    from manga_creator.domain.archive_extractor_repository import ExtractedImage
    from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
    from manga_creator.domain.file_repository import FileRepository


@dataclass(frozen=True)
@final
class ExtractPagesFromArchiveCommand(Command):
    """Command to extract pages from an archive file.

    Attributes:
        archive_path: Path to the archive file to extract.
    """

    archive_path: str


@dataclass(frozen=True)
@final
class ExtractPagesFromArchiveCommandHandler(CommandHandler[ExtractPagesFromArchiveCommand]):
    """Handler for extracting pages from archive files.

    Attributes:
        strategy: Strategy for extracting images from archive files.
    """

    strategy: ArchiveExtractorStrategy
    file_repository: FileRepository

    @override
    def handle(self, command: ExtractPagesFromArchiveCommand) -> None:
        images: list[ExtractedImage] = self.strategy.extract(command.archive_path)
        print(f'{len(images)} images extracted from {command.archive_path}')

        output_directory, _ = splitext(command.archive_path)
        self.file_repository.create_directory(output_directory)
        for image in images:
            image_path = f'{output_directory}/{image.file_name()}'
            self.file_repository.create_file(image_path, image.image_bytes)
