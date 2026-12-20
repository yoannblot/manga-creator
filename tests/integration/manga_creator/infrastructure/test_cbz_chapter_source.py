from pathlib import Path
from typing import final
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

import pytest

from manga_creator.domain.chapter_source import UnreadableSourceError
from manga_creator.domain.cover_image import CoverImage
from manga_creator.domain.page_image import PageImage
from manga_creator.infrastructure.cbz_chapter_source import CbzChapterSource


@final
class TestCbzChapterSource:
    sut: CbzChapterSource

    def setup_method(self) -> None:
        self.sut = CbzChapterSource()

    @pytest.fixture
    def archive(self, tmp_path: Path) -> str:
        path = tmp_path / 'volume.cbz'
        with ZipFile(path, 'w') as archive:
            for name in ('ch 10/1.jpg', 'ch 9/10.jpg', 'ch 9/2.PNG', '__MACOSX/1.jpg', 'cover.webp'):
                archive.writestr(name, name.encode())
        return str(path)

    def test_it_supports_archives_only(self, tmp_path: Path, archive: str) -> None:
        assert self.sut.supports(archive)
        assert not self.sut.supports(str(tmp_path))

    def test_it_orders_chapters_and_pages_by_number(self, archive: str) -> None:
        chapters = self.sut.get_chapters(archive)

        assert [(c.number, [p.number for p in c.pages]) for c in chapters] == [(9, [2, 10]), (10, [1])]
        assert list(self.sut.read_images(archive)) == [
            PageImage(9, 2, 'png', b'ch 9/2.PNG'),
            PageImage(9, 10, 'jpg', b'ch 9/10.jpg'),
            PageImage(10, 1, 'jpg', b'ch 10/1.jpg'),
        ]

    def test_it_reads_the_cover(self, archive: str) -> None:
        assert self.sut.read_cover(archive) == CoverImage('webp', b'cover.webp')

    @pytest.mark.parametrize('compression', [ZIP_STORED, ZIP_DEFLATED])
    def test_it_rejects_a_corrupt_page(self, tmp_path: Path, compression: int) -> None:
        path = tmp_path / 'corrupt.cbz'
        with ZipFile(path, 'w', compression) as archive:
            archive.writestr('1/1.jpg', bytes(range(256)))
        content = bytearray(path.read_bytes())
        data_start = 30 + len('1/1.jpg')
        content[data_start : data_start + 20] = b'\xff' * 20
        _ = path.write_bytes(content)

        with pytest.raises(UnreadableSourceError, match=r'^unreadable archive \(.+\): /'):
            _ = list(self.sut.read_images(str(path)))

    def test_it_rejects_an_encrypted_archive(self, archive: str) -> None:
        content = bytearray(Path(archive).read_bytes())
        content[6] |= 1
        content[content.index(b'PK\x01\x02') + 8] |= 1
        _ = Path(archive).write_bytes(content)

        with pytest.raises(UnreadableSourceError, match=r'^unreadable archive \(.*encrypted.*\): /'):
            _ = list(self.sut.read_images(archive))
