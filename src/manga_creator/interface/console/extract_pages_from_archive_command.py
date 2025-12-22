"""CLI command to extract pages from a Manga archive file."""

import sys
from dataclasses import dataclass
from typing import Final, final

from manga_creator.application.extract_pages_from_archive import (
    ExtractPagesFromArchiveCommand,
    ExtractPagesFromArchiveCommandHandler,
)
from manga_creator.domain.archive_extractor_strategy import UnknownArchiveTypeError
from manga_creator.infrastructure.di.container import Container


@dataclass(frozen=True)
@final
class ExtractPagesFromArchiveConsoleCommand:
    """CLI command to extract pages from a Manga archive file."""

    handler: Final[ExtractPagesFromArchiveCommandHandler]

    def __call__(self, arguments: list[str]) -> None:
        """Execute the extract pages command with file path from CLI arguments.

        Args:
            arguments: Command line arguments. Format:
                [command_name, archive_path]
        """
        if len(arguments) < 2:
            print('Usage: python src/interface/console/extract_pages_from_archive_command.py <archive_path>')
            sys.exit(1)

        try:
            archive_path: str = arguments[1]
            self.handler.handle(ExtractPagesFromArchiveCommand(archive_path))
        except UnknownArchiveTypeError:
            print('Unknown archive type')
            sys.exit(1)


if __name__ == '__main__':
    container = Container()
    handler = container.extract_pages_command_handler()
    command = ExtractPagesFromArchiveConsoleCommand(handler)
    command(sys.argv)
