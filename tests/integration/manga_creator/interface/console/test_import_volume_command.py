import json
from pathlib import Path
from typing import final
from zipfile import ZipFile

import pytest

from config_di import create_production_container
from manga_creator.interface.console.common.console_command import Console
from manga_creator.interface.console.import_volume_command import ImportVolumeConsoleCommand
from tests.test_doubles import create_files

PAGES = ('Chapitre 1066/1.jpg', 'Chapitre 1066/2.png', 'Chapitre 1067/1.jpg')


@final
class TestImportVolumeConsoleCommand:
    sut: Console
    source: Path
    output: Path
    volume: Path

    @pytest.fixture(autouse=True)
    def set_up(self, tmp_path: Path) -> None:
        self.sut = create_production_container().get(Console)
        self.source = tmp_path / 'in'
        self.output = tmp_path / 'out'
        self.volume = self.output / 'One Piece - T106'

    def test_it_imports_a_directory(self, capsys: pytest.CaptureFixture[str]) -> None:
        create_files(self.source, *PAGES, 'cover.webp')

        self._import()

        assert self._imported_files() == {
            '1066/001.jpg': b'Chapitre 1066/1.jpg',
            '1066/002.png': b'Chapitre 1066/2.png',
            '1067/001.jpg': b'Chapitre 1067/1.jpg',
            'cover.webp': b'cover.webp',
        }
        assert (self.volume / 'one-piece-t106.json').read_text() == (
            '{\n  "series": "One Piece",\n  "volume": 106,\n  "cover": "cover.webp",\n  "chapters": [\n'
            '    {\n      "number": 1066,\n      "pages": 2\n    },\n'
            '    {\n      "number": 1067,\n      "pages": 1\n    }\n  ]\n}'
        )
        assert capsys.readouterr().out == f'Complete: {self.volume} (2 chapters, 3 pages)\n'

    def test_it_imports_an_archive_without_cover(self) -> None:
        with ZipFile(self.source, 'w') as archive:
            archive.writestr('1/1.jpg', b'page')

        self._import(series='Pokémon')

        volume = self.output / 'Pokémon - T106'
        assert (volume / '1' / '001.jpg').read_bytes() == b'page'
        manifest = json.loads((volume / 'pokémon-t106.json').read_text())
        assert manifest['series'] == 'Pokémon'
        assert manifest['cover'] is None

    @pytest.mark.parametrize('files', [PAGES, (*PAGES, 'cover.jpg')])
    def test_it_stops_when_the_volume_is_complete(
        self, files: tuple[str, ...], capsys: pytest.CaptureFixture[str]
    ) -> None:
        create_files(self.source, *files)
        self._import()
        _ = (self.volume / '1066' / '001.jpg').write_bytes(b'kept')
        (self.volume / 'one-piece-t106.json').unlink()
        _ = capsys.readouterr()

        self._import()

        assert capsys.readouterr().out == (f'Nothing to do, already complete: {self.volume} (2 chapters, 3 pages)\n')
        assert self._imported_files()['1066/001.jpg'] == b'kept'
        assert (self.volume / 'one-piece-t106.json').exists()

    def test_it_only_imports_what_is_missing(self, capsys: pytest.CaptureFixture[str]) -> None:
        create_files(self.source, *PAGES, 'Chapitre 1066/3.jpg', 'cover.jpg')
        self._import()
        _ = (self.volume / '1066' / '001.jpg').write_bytes(b'kept')
        for name in ('1066/002.png', '1066/003.jpg', '1067/001.jpg', 'cover.jpg'):
            (self.volume / name).unlink()
        (self.volume / '1067').rmdir()
        _ = capsys.readouterr()

        self._import()

        assert capsys.readouterr().out == (
            f'{self.volume} is incomplete, importing what is missing:\n'
            '- chapter 1066, pages: 2, 3\n'
            '- chapter 1067, pages: 1\n'
            '- cover\n'
            f'Complete: {self.volume} (2 chapters, 4 pages)\n'
        )
        assert self._imported_files() == {
            '1066/001.jpg': b'kept',
            '1066/002.png': b'Chapitre 1066/2.png',
            '1066/003.jpg': b'Chapitre 1066/3.jpg',
            '1067/001.jpg': b'Chapitre 1067/1.jpg',
            'cover.jpg': b'cover.jpg',
        }

    def test_it_does_not_import_the_cover_twice(self, capsys: pytest.CaptureFixture[str]) -> None:
        create_files(self.source, *PAGES, 'cover.jpg')
        self._import()
        _ = (self.volume / 'cover.jpg').write_bytes(b'kept')
        (self.volume / '1067' / '001.jpg').unlink()
        _ = capsys.readouterr()

        self._import()

        assert '- cover' not in capsys.readouterr().out
        assert self._imported_files()['cover.jpg'] == b'kept'

    def test_the_manifest_describes_the_result_of_several_sources(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        create_files(self.source, *PAGES, 'cover.jpg')
        self._import()
        _ = capsys.readouterr()
        self.source = tmp_path / 'other'
        create_files(self.source, 'Chapitre 1067/1.jpg', 'Chapitre 1068/1.jpg')

        self._import()

        assert json.loads((self.volume / 'one-piece-t106.json').read_text()) == {
            'series': 'One Piece',
            'volume': 106,
            'cover': 'cover.jpg',
            'chapters': [{'number': 1066, 'pages': 2}, {'number': 1067, 'pages': 1}, {'number': 1068, 'pages': 1}],
        }
        assert capsys.readouterr().out.endswith(f'Complete: {self.volume} (3 chapters, 4 pages)\n')

    def test_it_writes_nothing_when_the_merge_would_leave_a_gap(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        create_files(self.source, 'Chapitre 1066/1.jpg')
        self._import()
        before = self._imported_files()
        _ = capsys.readouterr()
        self.source = tmp_path / 'other'
        create_files(self.source, 'Chapitre 1068/1.jpg', 'cover.jpg')

        with pytest.raises(SystemExit) as exc_info:
            self._import()

        assert exc_info.value.code == 1
        assert capsys.readouterr().out == 'chapter 1067 is missing\n'
        assert self._imported_files() == before

    def test_it_writes_nothing_when_the_source_lacks_a_page(self, capsys: pytest.CaptureFixture[str]) -> None:
        create_files(self.source, 'Chapitre 1066/2.jpg')

        with pytest.raises(SystemExit) as exc_info:
            self._import()

        assert exc_info.value.code == 1
        assert capsys.readouterr().out == 'chapter 1066 is missing pages: 1\n'
        assert not self.output.exists()

    def test_it_exits_when_the_source_is_not_supported(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self._import()
        assert exc_info.value.code == 1
        assert capsys.readouterr().out == f'missing or unsupported source: {self.source}\n'

    @pytest.mark.parametrize('arguments', [[], ['One Piece', '106', 'in'], ['One Piece', 'one', 'in', 'out']])
    def test_it_prints_usage_on_invalid_arguments(
        self, arguments: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['console.py', ImportVolumeConsoleCommand.name, *arguments])
        assert exc_info.value.code == 1
        assert 'Usage: python3 console.py import-volume' in capsys.readouterr().out

    def _import(self, series: str = 'One Piece') -> None:
        self.sut(['console.py', 'import-volume', series, '106', str(self.source), str(self.output)])

    def _imported_files(self) -> dict[str, bytes]:
        return {
            str(path.relative_to(self.volume)): path.read_bytes()
            for path in self.volume.rglob('*')
            if path.is_file() and path.suffix != '.json'
        }
