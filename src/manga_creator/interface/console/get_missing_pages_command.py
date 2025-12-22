"""CLI command for retrieving missing pages in a manga chapter."""

import sys
from dataclasses import dataclass
from typing import final

from manga_creator.application.get_missing_pages import GetMissingPagesQuery, GetMissingPagesQueryHandler
from manga_creator.infrastructure.di.container import Container


@dataclass(frozen=True)
@final
class GetMissingPagesConsoleCommand:
    """CLI command to retrieve missing pages in a manga chapter."""

    handler: GetMissingPagesQueryHandler

    def __call__(self, arguments: list[str]) -> None:
        """Execute the missing pages command with directory path from CLI arguments."""
        if len(arguments) < 2:
            print('Usage: python src/interface/console/get_missing_pages_command.py <directory_path>')
            sys.exit(1)

        response = self.handler.handle(GetMissingPagesQuery(arguments[1]))

        if not response.missing_pages:
            print('chapter complete')
        else:
            pages_str = ', '.join(str(page) for page in response.missing_pages)
            print(f'chapter is missing pages: {pages_str}')


if __name__ == '__main__':
    container = Container()
    handler = container.get_missing_pages_query_handler()
    command = GetMissingPagesConsoleCommand(handler)
    command(sys.argv)
