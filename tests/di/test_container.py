"""Test DI container with test doubles for unit and integration tests."""

from dependency_injector import containers, providers

from manga_creator.application.extract_pages_from_archive import ExtractPagesFromArchiveCommandHandler
from manga_creator.application.get_missing_pages import GetMissingPagesQueryHandler
from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
from manga_creator.infrastructure.path_file_repository import PathFileRepository
from tests.test_doubles import FakeArchiveExtractorRepository, FakeMangaChapterRepository


class TestContainer(containers.DeclarativeContainer):
    __test__ = False

    """Test DI Container with test doubles for all dependencies.

    Used in unit and integration tests to inject fake implementations
    instead of real services. This allows tests to run in isolation
    without side effects.
    """

    # Infrastructure Layer - Test doubles
    manga_chapter_repository = providers.Singleton(FakeMangaChapterRepository)
    archive_extractor_strategy = ArchiveExtractorStrategy([FakeArchiveExtractorRepository()])

    # Application Layer - Query handlers
    get_missing_pages_query_handler = providers.Factory(
        GetMissingPagesQueryHandler,
        repository=manga_chapter_repository,
    )

    # Application Layer - Command handlers
    extract_pages_command_handler = providers.Factory(
        ExtractPagesFromArchiveCommandHandler, archive_extractor_strategy, PathFileRepository()
    )
