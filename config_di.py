"""Production DI container configuration."""

from manga_creator.application.build_volume import BuildVolumeCommandHandler
from manga_creator.application.extract_pages_from_archive import (
    ExtractPagesFromArchiveCommandHandler,
)
from manga_creator.application.import_volume import ImportVolumeCommandHandler
from manga_creator.di import DIContainer
from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
from manga_creator.domain.chapter_source import ChapterSource
from manga_creator.domain.chapter_source_strategy import ChapterSourceStrategy
from manga_creator.domain.file_repository import FileRepository
from manga_creator.domain.volume_exporter import VolumeExporter
from manga_creator.infrastructure.cbz_chapter_source import CbzChapterSource
from manga_creator.infrastructure.cbz_volume_exporter import CbzVolumeExporter
from manga_creator.infrastructure.directory_chapter_source import (
    DirectoryChapterSource,
)
from manga_creator.infrastructure.path_file_repository import PathFileRepository
from manga_creator.interface.console.build_volume_command import (
    BuildVolumeConsoleCommand,
)
from manga_creator.interface.console.common.console_command import Console
from manga_creator.interface.console.extract_pages_from_archive_command import (
    ExtractPagesFromArchiveConsoleCommand,
)
from manga_creator.interface.console.import_volume_command import (
    ImportVolumeConsoleCommand,
)


def create_production_container() -> DIContainer:
    """Create and configure the production DI container.

    Returns:
        Configured DIContainer instance.
    """
    container = DIContainer()

    # Auto-discover and bind all implementations
    container.auto_bind("manga_creator")

    # Explicit bindings for interfaces -> implementations
    container.bind(FileRepository, PathFileRepository)
    container.bind(ChapterSource, DirectoryChapterSource)
    container.bind(VolumeExporter, CbzVolumeExporter)

    # Explicit binding for complex cases that auto-binding can't handle
    # ArchiveExtractorStrategy with empty repository list (implementations come later)
    empty_strategy = ArchiveExtractorStrategy([])
    container.bind(ArchiveExtractorStrategy, lambda: empty_strategy)

    # Bind handlers using factories that resolve their dependencies
    container.bind(
        ExtractPagesFromArchiveCommandHandler,
        lambda: ExtractPagesFromArchiveCommandHandler(
            strategy=container.get(ArchiveExtractorStrategy),
            file_repository=container.get(FileRepository),
        ),
    )

    container.bind(
        BuildVolumeCommandHandler,
        lambda: BuildVolumeCommandHandler(
            source=container.get(ChapterSource),
            exporter=container.get(VolumeExporter),
        ),
    )

    container.bind(
        ImportVolumeCommandHandler,
        lambda: ImportVolumeCommandHandler(
            strategy=ChapterSourceStrategy((DirectoryChapterSource(), CbzChapterSource())),
            imported=DirectoryChapterSource(),
            file_repository=container.get(FileRepository),
        ),
    )

    # Bind console commands with their dependencies
    container.bind(
        ExtractPagesFromArchiveConsoleCommand,
        lambda: ExtractPagesFromArchiveConsoleCommand(
            handler=container.get(ExtractPagesFromArchiveCommandHandler)
        ),
    )

    container.bind(
        BuildVolumeConsoleCommand,
        lambda: BuildVolumeConsoleCommand(
            handler=container.get(BuildVolumeCommandHandler)
        ),
    )

    container.bind(
        ImportVolumeConsoleCommand,
        lambda: ImportVolumeConsoleCommand(
            handler=container.get(ImportVolumeCommandHandler)
        ),
    )

    console_commands = [
        container.get(command_class) for command_class in container.get_all_console_commands()
    ]
    container.bind(Console, lambda: Console(commands=console_commands))

    return container
