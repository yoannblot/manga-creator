"""File system repository implementation using pathlib."""

from dataclasses import dataclass
from pathlib import Path
from typing import final, override

from manga_creator.domain.file_repository import FileRepository


@dataclass(frozen=True)
@final
class PathFileRepository(FileRepository):
    """File system repository implementation using pathlib.Path.

    Provides concrete implementations for creating directories and files
    on the file system.
    """

    @override
    def create_directory(self, path: str) -> None:
        """Create a directory at the specified path.

        Creates the directory and any parent directories as needed.
        If the directory already exists, no action is taken.

        Args:
            path: The directory path to create.
        """
        output_directory = Path(path)
        output_directory.mkdir(parents=True, exist_ok=True)

    @override
    def create_file(self, path: str, content: bytes) -> None:
        """Create a file with the specified binary content, and its missing parent directories.

        Written aside then renamed: an interruption never leaves a truncated file behind.

        Args:
            path: The file path to create.
            content: The binary content to write to the file.
        """
        file = Path(path)
        file.parent.mkdir(parents=True, exist_ok=True)
        partial = file.with_name(f'.{file.name}.part')
        _ = partial.write_bytes(data=content)
        _ = partial.replace(file)
