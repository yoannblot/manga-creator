"""Command handler for extracting pages from PDF files."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, final, override

from application.common.command import Command, CommandHandler

if TYPE_CHECKING:
    from domain.archive_extractor_repository import ExtractedImage
    from domain.archive_extractor_strategy import ArchiveExtractorStrategy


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

    @override
    def handle(self, command: ExtractPagesFromArchiveCommand) -> None:
        images: list[ExtractedImage] = self.strategy.extract(command.archive_path)
        print(f'{len(images)} images extracted from {command.archive_path}')
