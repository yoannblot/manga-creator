import sys

from config_di import create_production_container
from manga_creator.interface.console.common.console_command import Console

if len(sys.argv) < 2:
    print("Usage: python3 <command> <args>")
    sys.exit(1)

container = create_production_container()
console = container.get(Console)
console(sys.argv)
