"""Production DI container configuration."""

from manga_creator.application.extract_pages_from_archive import ExtractPagesFromArchiveCommandHandler
from manga_creator.application.get_missing_pages import GetMissingPagesQueryHandler
from manga_creator.di import DIContainer
from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
from manga_creator.domain.file_repository import FileRepository
from manga_creator.domain.manga_chapter_repository import MangaChapterRepository
from manga_creator.infrastructure.file_manga_chapter_repository import FileMangaChapterRepository
from manga_creator.infrastructure.path_file_repository import PathFileRepository


def create_production_container() -> DIContainer:
    """Create and configure the production DI container.

    Returns:
        Configured DIContainer instance.
    """
    container = DIContainer()

    # Auto-discover and bind all implementations
    container.auto_bind('manga_creator')

    # Explicit bindings for interfaces -> implementations
    container.bind(MangaChapterRepository, FileMangaChapterRepository)
    container.bind(FileRepository, PathFileRepository)

    # Explicit binding for complex cases that auto-binding can't handle
    # ArchiveExtractorStrategy with empty repository list (implementations come later)
    empty_strategy = ArchiveExtractorStrategy([])
    container.bind(ArchiveExtractorStrategy, lambda: empty_strategy)

    # Bind handlers using factories that resolve their dependencies
    container.bind(
        GetMissingPagesQueryHandler,
        lambda: GetMissingPagesQueryHandler(repository=container.get(MangaChapterRepository)),
    )

    container.bind(
        ExtractPagesFromArchiveCommandHandler,
        lambda: ExtractPagesFromArchiveCommandHandler(
            strategy=container.get(ArchiveExtractorStrategy),
            file_repository=container.get(FileRepository),
        ),
    )

    return container
