import sys

from config_di import create_production_container
from manga_creator.interface.console.extract_pages_from_archive_command import ExtractPagesFromArchiveConsoleCommand
from manga_creator.interface.console.get_missing_pages_command import GetMissingPagesConsoleCommand

if len(sys.argv) < 2:
    print("Usage: python3 <command> <args>")
    sys.exit(1)

command_name: str = sys.argv[1]

# Create container with all bindings configured
container = create_production_container()

# Resolve command with full dependency tree auto-resolved
if command_name == GetMissingPagesConsoleCommand.name:
    command = container.get(GetMissingPagesConsoleCommand)
elif command_name == ExtractPagesFromArchiveConsoleCommand.name:
    command = container.get(ExtractPagesFromArchiveConsoleCommand)
else:
    print("No valid command found")
    sys.exit(1)

command(sys.argv)
