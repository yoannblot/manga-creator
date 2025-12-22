from typing import final

import pytest

from manga_creator.domain.archive_extractor_repository import ExtractedImage


@final
class TestExtractedImage:
    @pytest.mark.parametrize(
        ('page_number', 'expected_filename'),
        [
            (1, '001.jpg'),
            (12, '012.jpg'),
            (123, '123.jpg'),
            (1234, '1234.jpg'),
        ],
    )
    def test_file_name_formatting(self, page_number: int, expected_filename: str) -> None:
        sut = ExtractedImage(b'', page_number)
        assert sut.file_name() == expected_filename
