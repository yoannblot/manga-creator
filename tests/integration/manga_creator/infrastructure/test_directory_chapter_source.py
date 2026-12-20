from pathlib import Path
from typing import final

import pytest

from manga_creator.domain.chapter_source import UnreadableSourceError
from manga_creator.domain.cover_image import CoverImage
from manga_creator.infrastructure.directory_chapter_source import DirectoryChapterSource
from tests.test_doubles import create_files


@final
class TestDirectoryChapterSource:
    sut: DirectoryChapterSource

    def setup_method(self) -> None:
        self.sut = DirectoryChapterSource()

    def test_it_orders_chapters_and_pages_by_number(self, tmp_path: Path) -> None:
        create_files(tmp_path, 'Ch 10/1.jpg', 'Ch 9/10.jpg', 'Ch 9/page-2.PNG', 'Ch 9/001.webp')

        chapters = self.sut.get_chapters(str(tmp_path))
        images = list(self.sut.read_images(str(tmp_path)))

        assert [(c.number, [p.number for p in c.pages]) for c in chapters] == [(9, [1, 2, 10]), (10, [1])]
        assert [(i.chapter_number, i.page_number, i.extension, i.content) for i in images] == [
            (9, 1, 'webp', b'Ch 9/001.webp'),
            (9, 2, 'png', b'Ch 9/page-2.PNG'),
            (9, 10, 'jpg', b'Ch 9/10.jpg'),
            (10, 1, 'jpg', b'Ch 10/1.jpg'),
        ]

    def test_it_ignores_hidden_and_non_image_files(self, tmp_path: Path) -> None:
        create_files(
            tmp_path,
            'cover.jpg',
            '.git/1.jpg',
            '__MACOSX/1.jpg',
            'Dr. 1/1.jpeg',
            'Dr. 1/._2.jpg',
            'Dr. 1/notes.txt',
            'Dr. 1/Thumbs.db',
        )
        assert [image.file_name() for image in self.sut.read_images(str(tmp_path))] == ['0001-001.jpeg']

    @pytest.mark.parametrize('name', ['2.gif', '2.tif', '2'])
    def test_it_rejects_an_unsupported_page_format(self, tmp_path: Path, name: str) -> None:
        create_files(tmp_path, 'ch 1/1.jpg', f'ch 1/{name}')
        with pytest.raises(UnreadableSourceError) as exc_info:
            _ = self.sut.get_chapters(str(tmp_path))
        assert str(exc_info.value) == f'unsupported page format: {tmp_path}/ch 1/{name}'

    def test_it_rejects_a_missing_directory(self) -> None:
        with pytest.raises(UnreadableSourceError) as exc_info:
            _ = self.sut.get_chapters('/does/not/exist')
        assert str(exc_info.value) == 'not a directory: /does/not/exist'

    @pytest.mark.parametrize('name', ['bonus/1.jpg', 'ch 10.5/1.jpg', 'ch 10,5/1.jpg', 'ch 1/cover.jpg', 'ch 1/2b.jpg'])
    def test_it_rejects_names_without_a_whole_number(self, tmp_path: Path, name: str) -> None:
        create_files(tmp_path, name)
        with pytest.raises(UnreadableSourceError, match=r'^name must end with a whole number: /'):
            _ = self.sut.get_chapters(str(tmp_path))

    @pytest.mark.parametrize(('first', 'second'), [('a 1/1.jpg', 'b 01/1.jpg'), ('a 1/1.jpg', 'a 1/1.png')])
    def test_it_rejects_the_same_number_twice(self, tmp_path: Path, first: str, second: str) -> None:
        create_files(tmp_path, first, second)
        with pytest.raises(UnreadableSourceError, match=r'^same number as (a 1|1\.jpg): /'):
            _ = self.sut.get_chapters(str(tmp_path))

    def test_it_supports_directories_only(self, tmp_path: Path) -> None:
        create_files(tmp_path, 'file.cbz')
        assert self.sut.supports(str(tmp_path))
        assert not self.sut.supports(str(tmp_path / 'file.cbz'))

    def test_it_reads_the_first_cover(self, tmp_path: Path) -> None:
        create_files(tmp_path, 'Back.jpg', 'Cover.TXT', 'cover.png', 'Cover.WEBP')
        cover = self.sut.read_cover(str(tmp_path))
        assert cover == CoverImage('webp', b'Cover.WEBP')

    def test_it_has_no_cover(self, tmp_path: Path) -> None:
        create_files(tmp_path, 'ch 1/1.jpg')
        assert self.sut.read_cover(str(tmp_path)) is None
