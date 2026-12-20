"""Repository interface for file system operations."""

from abc import ABC, abstractmethod


class FileRepository(ABC):
    """Repository interface for file system operations.

    Defines the contract for creating directories and files.
    Implementations should handle the actual file system interactions.
    """

    @abstractmethod
    def create_directory(self, path: str) -> None:
        """Create a directory at the specified path.

        Args:
            path: The directory path to create.
        """
        ...

    @abstractmethod
    def create_file(self, path: str, content: bytes) -> None:
        """Create a file with the specified content at the given path, and its missing parent directories.

        Args:
            path: The file path to create.
            content: The binary content to write to the file.
        """
        ...
