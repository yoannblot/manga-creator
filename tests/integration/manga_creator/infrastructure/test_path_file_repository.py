from pathlib import Path
from typing import final

import pytest

from manga_creator.infrastructure.path_file_repository import PathFileRepository


@final
class TestPathFileRepository:
    def test_it_creates_missing_parent_directories(self, tmp_path: Path) -> None:
        PathFileRepository().create_directory(str(tmp_path / 'parent' / 'child'))
        assert (tmp_path / 'parent' / 'child').is_dir()

    def test_it_accepts_an_existing_directory(self, tmp_path: Path) -> None:
        PathFileRepository().create_directory(str(tmp_path))
        assert tmp_path.is_dir()

    def test_it_creates_the_parent_directories_of_a_file(self, tmp_path: Path) -> None:
        PathFileRepository().create_file(str(tmp_path / 'parent' / 'child' / '1.jpg'), b'page')
        assert (tmp_path / 'parent' / 'child' / '1.jpg').read_bytes() == b'page'

    def test_it_replaces_a_file_without_leaving_a_partial_one(self, tmp_path: Path) -> None:
        target = tmp_path / '001.jpg'
        _ = target.write_bytes(b'old')

        PathFileRepository().create_file(str(target), b'new')

        assert target.read_bytes() == b'new'
        assert list(tmp_path.iterdir()) == [target]

    def test_an_interrupted_write_keeps_the_target_untouched(self, tmp_path: Path) -> None:
        (tmp_path / '.001.jpg.part').mkdir()

        with pytest.raises(IsADirectoryError):
            PathFileRepository().create_file(str(tmp_path / '001.jpg'), b'new')

        assert not (tmp_path / '001.jpg').exists()
