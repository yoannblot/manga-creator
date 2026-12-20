"""Domain model for the image of a manga page."""

from dataclasses import dataclass
from typing import final


@dataclass(frozen=True)
@final
class PageImage:
    """Immutable value object holding the image of one page.

    Attributes:
        chapter_number: Number of the chapter the page belongs to.
        page_number: Number of the page in its chapter.
        extension: Image file extension, without the dot.
        content: The image data as bytes.
    """

    chapter_number: int
    page_number: int
    extension: str
    content: bytes

    def file_name(self) -> str:
        """Get a file name whose alphabetical order is the reading order.

        Chapters take 4 digits because long series go past chapter 1000.
        """
        return f'{self.chapter_number:04d}-{self.page_number:03d}.{self.extension}'

    def path_in_volume(self) -> str:
        """Get the path of the page in a volume directory, such as '1066/002.jpg'."""
        return f'{self.chapter_number}/{self.page_number:03d}.{self.extension}'
