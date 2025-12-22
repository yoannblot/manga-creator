"""Repository interface for Archive image extraction."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final


@final
class ArchiveFileNotFoundError(ValueError):
    """Exception raised when an archive file cannot be found.

    Attributes:
        archive_path: The path to the archive file that was not found.
    """

    def __init__(self, archive_path: str) -> None:
        """Initialize the exception.

        Args:
            archive_path: The path to the archive file that was not found.
        """
        self.archive_path = archive_path
        super().__init__(f'Archive file not found: {archive_path}')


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
