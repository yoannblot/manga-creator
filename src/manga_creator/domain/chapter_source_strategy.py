"""Strategy choosing how to read a volume from the format of its location."""

from dataclasses import dataclass
from typing import final

from manga_creator.domain.chapter_source import ChapterSource, UnreadableSourceError


@dataclass(frozen=True)
@final
class ChapterSourceStrategy:
    """Select the chapter source able to read a location.

    Attributes:
        sources: Sources to try, in order.
    """

    sources: tuple[ChapterSource, ...]

    def select(self, location: str) -> ChapterSource:
        """Get the first source supporting the location.

        Args:
            location: Where the volume is.

        Raises:
            UnreadableSourceError: If no source supports the location.
        """
        for source in self.sources:
            if source.supports(location):
                return source

        raise UnreadableSourceError(location, 'missing or unsupported source')
