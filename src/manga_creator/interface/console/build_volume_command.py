"""CLI command building a manga volume from a directory of chapters."""

import sys
from dataclasses import dataclass
from typing import override

from manga_creator.application.build_volume import BuildVolumeCommand, BuildVolumeCommandHandler
from manga_creator.domain.chapter_source import UnreadableSourceError
from manga_creator.domain.manga_volume import IncompleteVolumeError
from manga_creator.interface.console.common.console_command import ConsoleCommand, console


@dataclass(frozen=True)
@console('build-volume')
class BuildVolumeConsoleCommand(ConsoleCommand):
    """CLI command to build a manga volume from a directory of chapters."""

    handler: BuildVolumeCommandHandler

    @override
    def __call__(self, arguments: list[str]) -> None:
        """Execute the build volume command.

        Args:
            arguments: Command line arguments. Format:
                [script, command_name, series, volume_number, source_directory, output_directory]
        """
        if len(arguments) != 6 or not arguments[3].isdecimal():
            print(
                'Usage: python3 console.py build-volume <series> <volume_number> <source_directory> <output_directory>'
            )
            sys.exit(1)

        _, _, series, volume_number, source, output_directory = arguments
        try:
            self.handler.handle(BuildVolumeCommand(series, int(volume_number), source, output_directory))
        except (UnreadableSourceError, IncompleteVolumeError, OSError) as error:
            print(error)
            sys.exit(1)
