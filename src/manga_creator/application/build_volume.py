"""Command handler building a manga volume from its chapters."""

from dataclasses import dataclass
from typing import final, override

from manga_creator.application.common.command import Command, CommandHandler
from manga_creator.domain.chapter_source import ChapterSource
from manga_creator.domain.manga_volume import MangaVolume
from manga_creator.domain.volume_exporter import VolumeExporter


@dataclass(frozen=True)
@final
class BuildVolumeCommand(Command):
    """Command to build a manga volume.

    Attributes:
        series: Name of the manga series.
        volume_number: Number of the volume to build.
        source_location: Where the chapters are.
        output_directory: Directory receiving the volume.
    """

    series: str
    volume_number: int
    source_location: str
    output_directory: str


@dataclass(frozen=True)
@final
class BuildVolumeCommandHandler(CommandHandler[BuildVolumeCommand]):
    """Handler for building a manga volume.

    Attributes:
        source: Where chapters are read from.
        exporter: How the volume is written.
    """

    source: ChapterSource
    exporter: VolumeExporter

    @override
    def handle(self, command: BuildVolumeCommand) -> None:
        """Build the volume, or fail without writing anything if it is incomplete.

        Args:
            command: The volume to build.

        Raises:
            IncompleteVolumeError: If a chapter or a page is missing.
        """
        chapters = self.source.get_chapters(command.source_location)
        volume = MangaVolume(command.series, command.volume_number, tuple(chapters))
        volume.ensure_complete()

        images = self.source.read_images(command.source_location)
        path = self.exporter.export(volume, images, command.output_directory)
        print(f'{volume.title()} written to {path}')
