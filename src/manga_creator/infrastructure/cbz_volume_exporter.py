"""Volume exporter writing CBZ comic book archives."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import final, override
from zipfile import ZipFile

from manga_creator.domain.manga_volume import MangaVolume
from manga_creator.domain.page_image import PageImage
from manga_creator.domain.volume_exporter import VolumeExporter


@dataclass(frozen=True)
@final
class CbzVolumeExporter(VolumeExporter):
    """Write a volume as a CBZ file, which Kobo e-readers open natively."""

    @override
    def export(self, volume: MangaVolume, images: Iterable[PageImage], output_directory: str) -> str:
        directory = Path(output_directory)
        directory.mkdir(parents=True, exist_ok=True)
        file_name = re.sub(r'[/\\:*?"<>|]', '-', volume.title())
        target = directory / f'{file_name}.cbz'

        # Written aside then renamed: a failure never leaves a truncated volume behind
        partial = directory / f'{file_name}.cbz.part'
        try:
            # No compression: images already are compressed
            with ZipFile(partial, 'w') as archive:
                for image in images:
                    archive.writestr(image.file_name(), image.content)
            _ = partial.replace(target)
        finally:
            partial.unlink(missing_ok=True)

        return str(target)
