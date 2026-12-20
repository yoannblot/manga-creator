from pathlib import Path
from typing import final
from zipfile import ZipFile

import pytest

from config_di import create_production_container
from manga_creator.interface.console.build_volume_command import BuildVolumeConsoleCommand
from manga_creator.interface.console.common.console_command import Console


@final
class TestBuildVolumeConsoleCommand:
    sut: Console

    def setup_method(self) -> None:
        self.sut = create_production_container().get(Console)

    def test_it_builds_a_volume(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self._create_pages(tmp_path, 'Chapitre 1/1.jpg', 'Chapitre 1/2.jpg', 'Chapitre 2/1.jpg')

        self.sut(['console.py', 'build-volume', 'Dr. Stone', '1', str(tmp_path / 'in'), str(tmp_path / 'out')])

        target = tmp_path / 'out' / 'Dr. Stone - Tome 01.cbz'
        assert capsys.readouterr().out == f'Dr. Stone - Tome 01 written to {target}\n'
        with ZipFile(target) as archive:
            assert archive.namelist() == ['0001-001.jpg', '0001-002.jpg', '0002-001.jpg']

    def test_it_writes_nothing_when_a_page_is_missing(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self._create_pages(tmp_path, 'Chapitre 1/2.jpg')

        with pytest.raises(SystemExit) as exc_info:
            self.sut(['console.py', 'build-volume', 'Dr. Stone', '1', str(tmp_path / 'in'), str(tmp_path / 'out')])

        assert exc_info.value.code == 1
        assert capsys.readouterr().out == 'chapter 1 is missing pages: 1\n'
        assert not (tmp_path / 'out').exists()

    def test_it_exits_when_the_source_is_unreadable(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['console.py', 'build-volume', 'Dr. Stone', '1', '/nowhere', '/nowhere'])
        assert exc_info.value.code == 1
        assert capsys.readouterr().out == 'not a directory: /nowhere\n'

    def test_it_exits_when_the_output_is_a_file(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self._create_pages(tmp_path, 'Chapitre 1/1.jpg')
        output = tmp_path / 'out'
        output.touch()

        with pytest.raises(SystemExit) as exc_info:
            self.sut(['console.py', 'build-volume', 'Dr. Stone', '1', str(tmp_path / 'in'), str(output)])

        assert exc_info.value.code == 1
        assert str(output) in capsys.readouterr().out

    @pytest.mark.parametrize('arguments', [[], ['Dr. Stone', '1', 'in'], ['Dr. Stone', 'one', 'in', 'out']])
    def test_it_prints_usage_on_invalid_arguments(
        self, arguments: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['console.py', BuildVolumeConsoleCommand.name, *arguments])
        assert exc_info.value.code == 1
        assert 'Usage: python3 console.py build-volume' in capsys.readouterr().out

    @staticmethod
    def _create_pages(root: Path, *names: str) -> None:
        for name in names:
            path = root / 'in' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            _ = path.write_bytes(b'image')
