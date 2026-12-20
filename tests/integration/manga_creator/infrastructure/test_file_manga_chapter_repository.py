from pathlib import Path
from typing import final

import pytest

from manga_creator.domain.manga_chapter_repository import InvalidChapterNumberError
from manga_creator.infrastructure.file_manga_chapter_repository import (
    FileMangaChapterRepository,
)


@final
class TestFileMangaChapterRepository:
    @final
    class TestGetChapterNumber:
        sut: FileMangaChapterRepository

        def setup_method(self) -> None:
            self.sut = FileMangaChapterRepository()

        def test_it_throws_an_invalid_chapter_number_exception_when_directory_path_is_invalid(
            self,
        ):
            with pytest.raises(InvalidChapterNumberError) as exc_info:
                self.sut.get_chapter_number('path/to/chapter/xxx/')
            assert str(exc_info.value) == 'No chapter number found in directory: xxx'

        def test_it_returns_chapter_number_from_directory_path(self):
            assert self.sut.get_chapter_number('path/to/chapter/xxx-1/') == 1

        def test_it_returns_right_chapter_number_from_directory_path(self):
            assert self.sut.get_chapter_number('path/to/chapter/xxx-876/') == 876

    @final
    class TestGetPages:
        sut: FileMangaChapterRepository

        def setup_method(self) -> None:
            self.sut = FileMangaChapterRepository()

        def test_get_pages_with_invalid_directory_path(self) -> None:
            actual = self.sut.get_pages('/path/that/does/not/exist')
            assert actual == []

        def test_it_prints_invalid_file_name_when_not_number(
            self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
        ) -> None:
            # Arrange
            TestFileMangaChapterRepository.create_dummy_file(tmp_path, 'fake.jpg')

            # Act
            self.sut.get_pages(str(tmp_path))

            # Assert
            captured = capsys.readouterr()
            assert 'Invalid file name fake.jpg' in captured.out

        def test_it_keeps_reading_pages_after_an_invalid_file_name(self, tmp_path: Path) -> None:
            TestFileMangaChapterRepository.create_dummy_file(tmp_path, 'a.jpg')
            TestFileMangaChapterRepository.create_dummy_file(tmp_path, 'b-1.jpg')

            assert [page.number for page in self.sut.get_pages(str(tmp_path))] == [1]

        def test_get_pages_with_three_files_in_directory(self, tmp_path: Path) -> None:
            # Arrange
            TestFileMangaChapterRepository.create_dummy_file(tmp_path, '1.jpg')
            TestFileMangaChapterRepository.create_dummy_file(tmp_path, '2.jpg')
            TestFileMangaChapterRepository.create_dummy_file(tmp_path, '3.jpg')

            # Act
            actual = self.sut.get_pages(str(tmp_path))

            # Assert
            assert len(actual) == 3
            assert actual[0].number == 1
            assert actual[1].number == 2
            assert actual[2].number == 3

    @staticmethod
    def create_dummy_file(directory_path: Path, file_name: str) -> None:
        Path.write_text(directory_path / file_name, 'tmp content')
