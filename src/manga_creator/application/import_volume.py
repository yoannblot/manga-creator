"""Command handler importing a local volume into a clean, verifiable directory."""

import json
from dataclasses import dataclass
from typing import final, override

from manga_creator.application.common.command import Command, CommandHandler
from manga_creator.domain.chapter_source import ChapterSource
from manga_creator.domain.chapter_source_strategy import ChapterSourceStrategy
from manga_creator.domain.cover_image import CoverImage
from manga_creator.domain.file_repository import FileRepository
from manga_creator.domain.manga_volume import MangaVolume


@dataclass(frozen=True)
@final
class ImportVolumeCommand(Command):
    """Command to import a manga volume.

    Attributes:
        series: Name of the manga series.
        volume_number: Number of the volume to import.
        source_location: Directory or archive holding the chapters.
        output_directory: Directory receiving the volume directory.
    """

    series: str
    volume_number: int
    source_location: str
    output_directory: str


@dataclass(frozen=True)
@final
class ImportVolumeCommandHandler(CommandHandler[ImportVolumeCommand]):
    """Handler for importing a manga volume.

    Attributes:
        strategy: Chooses how to read the source from its format.
        imported: Reads what a previous import already wrote.
        file_repository: Writes the imported files.
    """

    strategy: ChapterSourceStrategy
    imported: ChapterSource
    file_repository: FileRepository

    @override
    def handle(self, command: ImportVolumeCommand) -> None:
        """Import the pages that are not there yet, or do nothing if the volume is complete.

        Args:
            command: The volume to import.

        Raises:
            UnreadableSourceError: If the source cannot be read without guessing.
            IncompleteVolumeError: If the source, or its merge with what is already imported, lacks a chapter
                or a page. Nothing is written then.
        """
        source = self.strategy.select(command.source_location)
        chapters = source.get_chapters(command.source_location)
        volume = MangaVolume(command.series, command.volume_number, tuple(chapters))
        volume.ensure_complete()

        directory = f'{command.output_directory}/{volume.directory_name()}'
        already_started = self.imported.supports(directory)
        imported_chapters = self.imported.get_chapters(directory) if already_started else []
        imported_cover = self.imported.read_cover(directory) if already_started else None

        # The directory may also hold chapters imported from another source
        result = volume.merged_with(imported_chapters)
        result.ensure_complete()

        missing_pages = volume.find_pages_missing_from(imported_chapters)
        missing_cover = None if imported_cover else source.read_cover(command.source_location)
        already_complete = not missing_pages and not missing_cover

        if already_started and not already_complete:
            print(f'{directory} is incomplete, importing what is missing:')
            for chapter, pages in missing_pages.items():
                print(f'- chapter {chapter}, pages: {", ".join(str(page) for page in pages)}')
            if missing_cover:
                print('- cover')

        if missing_cover:
            self.file_repository.create_file(f'{directory}/{missing_cover.file_name()}', missing_cover.content)
        if missing_pages:
            for image in source.read_images(command.source_location):
                if image.page_number in missing_pages.get(image.chapter_number, []):
                    self.file_repository.create_file(f'{directory}/{image.path_in_volume()}', image.content)

        manifest = _manifest(result, imported_cover or missing_cover)
        self.file_repository.create_file(f'{directory}/{result.manifest_name()}', manifest)

        status = 'Nothing to do, already complete' if already_complete else 'Complete'
        print(f'{status}: {directory} ({len(result.chapters)} chapters, {result.page_count()} pages)')


def _manifest(volume: MangaVolume, cover: CoverImage | None) -> bytes:
    content = {
        'series': volume.series,
        'volume': volume.number,
        'cover': cover.file_name() if cover else None,
        'chapters': [{'number': chapter.number, 'pages': len(chapter.pages)} for chapter in volume.chapters],
    }
    return json.dumps(content, indent=2).encode()
