"""Port giving access to the chapters of a volume, wherever they are stored."""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from typing import final, override

from manga_creator.domain.cover_image import CoverImage
from manga_creator.domain.manga_chapter import MangaChapter
from manga_creator.domain.page_image import PageImage


@dataclass(frozen=True)
@final
class UnreadableSourceError(ValueError):
    """Exception raised when a source cannot be read as a volume without guessing.

    Attributes:
        location: The faulty location.
        reason: What is wrong there.
    """

    location: str
    reason: str

    @override
    def __str__(self) -> str:
        return f'{self.reason}: {self.location}'


class ChapterSource(ABC):
    """Port to read the chapters and page images of one volume."""

    @abstractmethod
    def supports(self, location: str) -> bool:
        """Check if this source can read the given location.

        Args:
            location: Where the volume is.
        """
        ...

    @abstractmethod
    def get_chapters(self, location: str) -> list[MangaChapter]:
        """Get the chapters found at a location, in reading order.

        Args:
            location: Where the volume is, in the form the source understands.

        Returns:
            The chapters and their pages, without the image contents.

        Raises:
            UnreadableSourceError: If the chapters or pages cannot be identified.
        """
        ...

    @abstractmethod
    def read_images(self, location: str) -> Iterator[PageImage]:
        """Read page images one at a time, in reading order.

        Args:
            location: Where the volume is, in the form the source understands.

        Returns:
            An iterator, so that a whole volume never has to fit in memory.
        """
        ...

    @abstractmethod
    def read_cover(self, location: str) -> CoverImage | None:
        """Read the cover of the volume.

        Args:
            location: Where the volume is, in the form the source understands.

        Returns:
            The cover, or None if the volume has none.
        """
        ...
