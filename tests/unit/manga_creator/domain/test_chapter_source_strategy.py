from typing import final
from unittest.mock import MagicMock

import pytest

from manga_creator.domain.chapter_source import ChapterSource, UnreadableSourceError
from manga_creator.domain.chapter_source_strategy import ChapterSourceStrategy


def source(*, supports: bool) -> MagicMock:
    mock = MagicMock(spec=ChapterSource)
    mock.supports.return_value = supports
    return mock


@final
class TestChapterSourceStrategy:
    def test_it_selects_the_first_source_supporting_the_location(self) -> None:
        unsupported, first, second = source(supports=False), source(supports=True), source(supports=True)

        assert ChapterSourceStrategy((unsupported, first, second)).select('volume') is first
        unsupported.supports.assert_called_once_with('volume')

    def test_it_rejects_a_location_no_source_supports(self) -> None:
        with pytest.raises(UnreadableSourceError) as exc_info:
            _ = ChapterSourceStrategy((source(supports=False),)).select('volume')
        assert str(exc_info.value) == 'missing or unsupported source: volume'
