"""Port to export a manga volume to a readable format."""

from abc import ABC, abstractmethod
from collections.abc import Iterable

from manga_creator.domain.manga_volume import MangaVolume
from manga_creator.domain.page_image import PageImage


class VolumeExporter(ABC):
    """Port to write a volume in a given e-book format."""

    @abstractmethod
    def export(self, volume: MangaVolume, images: Iterable[PageImage], output_directory: str) -> str:
        """Write the volume to a file.

        Args:
            volume: The volume to export.
            images: Page images, in reading order.
            output_directory: Directory receiving the file, created if needed.

        Returns:
            Path of the written file.
        """
        ...
