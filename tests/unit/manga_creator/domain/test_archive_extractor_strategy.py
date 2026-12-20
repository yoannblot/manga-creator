from typing import final

import pytest

from manga_creator.domain.archive_extractor_strategy import (
    ArchiveExtractorStrategy,
    UnknownArchiveTypeError,
)
from tests.test_doubles import FAKE_ARCHIVE_PREFIX, FakeArchiveExtractorRepository


@final
class TestArchiveExtractorStrategy:
    sut: ArchiveExtractorStrategy

    def setup_method(self) -> None:
        self.sut = ArchiveExtractorStrategy([FakeArchiveExtractorRepository()])

    def test_it_throws_an_unknown_archive_type(self):
        with pytest.raises(UnknownArchiveTypeError) as exc_info:
            self.sut.extract('path')
        assert exc_info.value.archive_path == 'path'

    def test_it_returns_an_empty_list_on_empty_repository(self):
        actual = self.sut.extract(FAKE_ARCHIVE_PREFIX + '0')
        assert actual == []

    def test_it_returns_one_image(self):
        actual = self.sut.extract(FAKE_ARCHIVE_PREFIX + '1')
        assert len(actual) == 1

    def test_it_returns_two_images(self):
        actual = self.sut.extract(FAKE_ARCHIVE_PREFIX + '2')
        assert len(actual) == 2

    def test_it_returns_many_images(self):
        actual = self.sut.extract(FAKE_ARCHIVE_PREFIX + '5')
        assert len(actual) == 5
        for number, image in enumerate(actual):
            assert image.page_number == number + 1
