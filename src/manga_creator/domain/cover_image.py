"""Domain model for the cover of a manga volume."""

from dataclasses import dataclass
from typing import final


@dataclass(frozen=True)
@final
class CoverImage:
    """Immutable value object holding the cover of a volume.

    Attributes:
        extension: Image file extension, without the dot.
        content: The image data as bytes.
    """

    extension: str
    content: bytes

    def file_name(self) -> str:
        """Get the name of the cover file, such as 'cover.jpg'."""
        return f'cover.{self.extension}'
