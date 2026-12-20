from collections.abc import Iterator
from pathlib import Path
from typing import final
from zipfile import ZipFile

import pytest

from manga_creator.domain.manga_volume import MangaVolume
from manga_creator.domain.page_image import PageImage
from manga_creator.infrastructure.cbz_volume_exporter import CbzVolumeExporter

VOLUME = MangaVolume('Fate/Zero: "A"', 3, ())


@final
class TestCbzVolumeExporter:
    def test_it_writes_images_in_a_safely_named_archive(self, tmp_path: Path) -> None:
        images = [PageImage(1, 1, 'jpg', b'one'), PageImage(1, 2, 'png', b'two')]

        path = CbzVolumeExporter().export(VOLUME, images, str(tmp_path / 'new' / 'library'))

        assert path == str(tmp_path / 'new' / 'library' / 'Fate-Zero- -A- - Tome 03.cbz')
        with ZipFile(path) as archive:
            assert {name: archive.read(name) for name in archive.namelist()} == {
                '0001-001.jpg': b'one',
                '0001-002.png': b'two',
            }
        assert list(Path(path).parent.iterdir()) == [Path(path)]

    def test_a_failure_keeps_the_previous_archive(self, tmp_path: Path) -> None:
        def failing_images() -> Iterator[PageImage]:
            yield PageImage(1, 1, 'jpg', b'new')
            raise OSError

        previous = Path(CbzVolumeExporter().export(VOLUME, [PageImage(1, 1, 'jpg', b'old')], str(tmp_path)))
        content = previous.read_bytes()

        with pytest.raises(OSError, match=r'^$'):
            _ = CbzVolumeExporter().export(VOLUME, failing_images(), str(tmp_path))

        assert previous.read_bytes() == content
        assert list(tmp_path.iterdir()) == [previous]
