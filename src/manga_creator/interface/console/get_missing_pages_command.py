"""CLI command for retrieving missing pages in a manga chapter."""

import sys
from dataclasses import dataclass
from typing import override

from manga_creator.application.get_missing_pages import (
    GetMissingPagesQuery,
    GetMissingPagesQueryHandler,
)
from manga_creator.interface.console.common.console_command import ConsoleCommand, console


@dataclass(frozen=True)
@console('missing-pages')
class GetMissingPagesConsoleCommand(ConsoleCommand):
    """CLI command to retrieve missing pages in a manga chapter."""

    handler: GetMissingPagesQueryHandler

    @override
    def __call__(self, arguments: list[str]) -> None:
        """Execute the missing pages command with directory path from CLI arguments."""
        if len(arguments) < 3:
            print('Usage: python3 missing-pages <directory_path>')
            sys.exit(1)

        response = self.handler.handle(GetMissingPagesQuery(arguments[2]))

        if not response.missing_pages:
            print('chapter complete')
        else:
            pages_str = ', '.join(str(page) for page in response.missing_pages)
            print(f'chapter is missing pages: {pages_str}')
