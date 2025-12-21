"""Test DI container with test doubles for unit and integration tests."""

from dependency_injector import containers, providers

from application.chapter.get_missing_pages import GetMissingPagesQueryHandler
from tests.test_doubles import FakeMangaChapterRepository


class TestContainer(containers.DeclarativeContainer):
    __test__ = False

    """Test DI Container with test doubles for all dependencies.

    Used in unit and integration tests to inject fake implementations
    instead of real services. This allows tests to run in isolation
    without side effects.
    """

    # Infrastructure Layer - Test doubles
    manga_chapter_repository = providers.Singleton(FakeMangaChapterRepository)

    # Application Layer - Query handlers (same as production)
    get_missing_pages_query_handler = providers.Factory(
        GetMissingPagesQueryHandler,
        repository=manga_chapter_repository,
    )
