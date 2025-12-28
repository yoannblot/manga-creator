"""Strategy for archive image extraction using multiple repository implementations."""

from dataclasses import dataclass
from typing import final

from manga_creator.domain.archive_extractor_repository import (
    ArchiveExtractorRepository,
    ExtractedImage,
)


@dataclass(frozen=True)
@final
class UnknownArchiveTypeError(LookupError):
    """Exception raised when no repository supports the given archive file.

    Attributes:
        archive_path: The path to the unsupported archive file.
    """

    archive_path: str


@dataclass(frozen=True)
@final
class ArchiveExtractorStrategy:
    """Strategy for selecting and using appropriate archive extractor repositories.

    Uses a chain of repositories to find one that supports the given archive file
    and delegates extraction to that repository.

    Attributes:
        repositories: List of archive extractor repositories to try in order.
    """

    repositories: list[ArchiveExtractorRepository]

    def extract(self, archive_path: str) -> list[ExtractedImage]:
        """Extract images from an archive using the appropriate repository.

        Args:
            archive_path: Path to the archive file to extract images from.

        Returns:
            List of extracted images from the archive.

        Raises:
            UnknownArchiveTypeError: If no repository supports the archive type.
        """
        for repository in self.repositories:
            if repository.supports(archive_path):
                return repository.extract_images(archive_path)

        raise UnknownArchiveTypeError(archive_path)
