from typing import final

import pytest

from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.manga_page import MangaPage
from manga_creator.domain.manga_volume import IncompleteVolumeError, MangaVolume


def chapter(number: int, *pages: int) -> MangaChapter:
    return MangaChapter(number, [MangaPage(page) for page in pages])


@final
class TestMangaVolume:
    @pytest.mark.parametrize(('number', 'title'), [(1, 'Dr. Stone - Tome 01'), (112, 'Dr. Stone - Tome 112')])
    def test_it_has_a_title(self, number: int, title: str) -> None:
        assert MangaVolume('Dr. Stone', number, ()).title() == title

    def test_it_accepts_a_complete_volume_whatever_the_chapter_order(self) -> None:
        MangaVolume('Dr. Stone', 2, (chapter(9, 1, 2), chapter(8, 1), chapter(10, 1))).ensure_complete()

    @pytest.mark.parametrize(
        ('chapters', 'problems'),
        [
            ((), ('no chapter found',)),
            ((chapter(1),), ('chapter 1 is empty',)),
            ((chapter(1, 2, 4),), ('chapter 1 is missing pages: 1, 3',)),
            ((chapter(7, 1), chapter(10, 1)), ('chapter 8 is missing', 'chapter 9 is missing')),
            (
                (chapter(1), chapter(2, 1), chapter(4, 2)),
                ('chapter 3 is missing', 'chapter 1 is empty', 'chapter 4 is missing pages: 1'),
            ),
        ],
    )
    def test_it_rejects_an_incomplete_volume(
        self, chapters: tuple[MangaChapter, ...], problems: tuple[str, ...]
    ) -> None:
        with pytest.raises(IncompleteVolumeError) as exc_info:
            MangaVolume('Dr. Stone', 1, chapters).ensure_complete()
        assert exc_info.value.problems == problems
        assert str(exc_info.value) == '\n'.join(problems)

    @pytest.mark.parametrize(
        ('series', 'number', 'directory', 'manifest'),
        [
            ('One Piece', 106, 'One Piece - T106', 'one-piece-t106.json'),
            ('Dr. Stone', 1, 'Dr. Stone - T01', 'dr-stone-t01.json'),
            ('Fate/Zero: "A"', 3, 'Fate-Zero- -A- - T03', 'fate-zero-a-t03.json'),
        ],
    )
    def test_it_names_its_directory_and_manifest(self, series: str, number: int, directory: str, manifest: str) -> None:
        volume = MangaVolume(series, number, ())
        assert volume.directory_name() == directory
        assert volume.manifest_name() == manifest

    def test_it_counts_pages(self) -> None:
        assert MangaVolume('Dr. Stone', 1, (chapter(1, 1, 2), chapter(2, 1))).page_count() == 3

    def test_it_finds_the_pages_a_copy_lacks(self) -> None:
        volume = MangaVolume('Dr. Stone', 1, (chapter(1, 1, 2), chapter(2, 1, 2), chapter(3, 1)))
        assert volume.find_pages_missing_from([chapter(1, 1, 2), chapter(2, 2)]) == {2: [1], 3: [1]}

    def test_it_merges_with_a_copy(self) -> None:
        volume = MangaVolume('Dr. Stone', 1, (chapter(2, 1, 3),))
        merged = volume.merged_with([chapter(2, 2, 3), chapter(1, 1)])
        assert merged == MangaVolume('Dr. Stone', 1, (chapter(1, 1), chapter(2, 1, 2, 3)))
