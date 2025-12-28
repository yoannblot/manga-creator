"""CLI command to extract pages from a Manga archive file."""

import sys
from dataclasses import dataclass
from typing import override

from manga_creator.application.extract_pages_from_archive import (
    ExtractPagesFromArchiveCommand,
    ExtractPagesFromArchiveCommandHandler,
)
from manga_creator.domain.archive_extractor_strategy import UnknownArchiveTypeError
from manga_creator.interface.console.common.console_command import ConsoleCommand, console


@dataclass(frozen=True)
@console('extract-pages')
class ExtractPagesFromArchiveConsoleCommand(ConsoleCommand):
    """CLI command to extract pages from a Manga archive file."""

    handler: ExtractPagesFromArchiveCommandHandler

    @override
    def __call__(self, arguments: list[str]) -> None:
        """Execute the extract pages command with file path from CLI arguments.

        Args:
            arguments: Command line arguments. Format:
                [command_name, archive_path]
        """
        if len(arguments) < 3:
            print('Usage: python3 extract-pages <archive_path>')
            sys.exit(1)

        try:
            archive_path: str = arguments[2]
            self.handler.handle(ExtractPagesFromArchiveCommand(archive_path))
        except UnknownArchiveTypeError:
            print('Unknown archive type')
            sys.exit(1)
