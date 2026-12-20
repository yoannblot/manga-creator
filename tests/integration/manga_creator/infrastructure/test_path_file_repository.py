from pathlib import Path
from typing import final

from manga_creator.infrastructure.path_file_repository import PathFileRepository


@final
class TestPathFileRepository:
    def test_it_creates_missing_parent_directories(self, tmp_path: Path) -> None:
        PathFileRepository().create_directory(str(tmp_path / 'parent' / 'child'))
        assert (tmp_path / 'parent' / 'child').is_dir()

    def test_it_accepts_an_existing_directory(self, tmp_path: Path) -> None:
        PathFileRepository().create_directory(str(tmp_path))
        assert tmp_path.is_dir()
