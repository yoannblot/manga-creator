"""Repository interface for Archive image extraction."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final


@dataclass(frozen=True)
@final
class ExtractedImage:
    """Immutable value object representing an extracted image.

    Attributes:
        image_bytes: The image data as bytes.
        page_number: The page number where the image was found (1-indexed).
    """

    image_bytes: bytes
    page_number: int

    def file_name(self) -> str:
        """Generate a standard filename for this extracted image.

        Returns:
            A filename in the format '{page_number:03d}.jpg' (zero-padded to 3 digits).
        """
        return f'{self.page_number:03d}.jpg'


class ArchiveExtractorRepository(ABC):
    """Repository interface for archive image extraction.

    Defines the contract for extracting images from archive files.
    """

    @abstractmethod
    def supports(self, archive_path: str) -> bool:
        """Check if this repository supports the given archive file.

        Args:
            archive_path: Path to the archive file to check.

        Returns:
            True if this repository can extract images from the archive, False otherwise.
        """
        ...

    @abstractmethod
    def extract_images(self, archive_path: str) -> list[ExtractedImage]:
        """Extract images from an archive file.

        Args:
            archive_path: Path to archive file to extract images from.

        Returns:
            List of extracted images with page numbers (1-indexed).
        """
        ...
