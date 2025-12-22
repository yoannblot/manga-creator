"""Dependency injection container for manga-creator application."""

from dependency_injector import containers, providers

from manga_creator.application.extract_pages_from_archive import ExtractPagesFromArchiveCommandHandler
from manga_creator.application.get_missing_pages import GetMissingPagesQueryHandler
from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
from manga_creator.infrastructure.file_manga_chapter_repository import FileMangaChapterRepository
from manga_creator.infrastructure.path_file_repository import PathFileRepository


class Container(containers.DeclarativeContainer):
    """DI Container for dependency resolution across application layers.

    Provides auto-wired instances of application handlers and infrastructure
    services. Configuration can be overridden for testing.
    """

    # Infrastructure Layer - Repository implementations
    manga_chapter_repository = providers.Singleton(FileMangaChapterRepository)
    file_repository = providers.Singleton(PathFileRepository)

    # Application Layer - Query handlers
    get_missing_pages_query_handler = providers.Factory(
        GetMissingPagesQueryHandler,
        repository=manga_chapter_repository,
    )

    # Application Layer - Command handlers
    extract_pages_command_handler = providers.Factory(
        ExtractPagesFromArchiveCommandHandler, strategy=ArchiveExtractorStrategy([]), file_repository=file_repository
    )
