"""Test DI container with fake implementations for testing."""

from config_di import create_production_container
from manga_creator.di import DIContainer
from manga_creator.domain.archive_extractor_strategy import ArchiveExtractorStrategy
from manga_creator.domain.manga_chapter_repository import MangaChapterRepository
from tests.test_doubles import (
    FakeArchiveExtractorRepository,
    FakeMangaChapterRepository,
)


def create_test_container() -> DIContainer:
    """Create and configure the test DI container with fakes.

    This container replaces real implementations with test doubles,
    allowing tests to run in isolation without external dependencies.

    Returns:
        Configured DIContainer instance with test doubles.
    """
    container = create_production_container()

    container.bind(MangaChapterRepository, FakeMangaChapterRepository)
    container.bind(
        ArchiveExtractorStrategy,
        lambda: ArchiveExtractorStrategy([FakeArchiveExtractorRepository()]),
    )

    return container
