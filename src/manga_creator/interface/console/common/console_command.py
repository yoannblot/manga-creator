"""Console command protocol and decorator."""

from dataclasses import dataclass
from typing import Any, Protocol, final, runtime_checkable


@runtime_checkable
class ConsoleCommand(Protocol):
    """Protocol that all console commands must satisfy."""

    name: str

    def __call__(self, arguments: list[str]) -> None:
        """Execute the command with the provided arguments."""
        ...


def console(command_name: str) -> Any:
    """Decorator to add a command name to a console command class.

    Args:
        command_name: The command name (kebab-case, e.g., 'extract-pages').
    """

    def decorator(cls: type[ConsoleCommand]) -> type[ConsoleCommand]:
        cls.name = command_name

        return final(cls)

    return decorator


@dataclass(frozen=True)
@final
class Console:
    """Main console dispatcher that routes commands to their implementations."""

    commands: list[ConsoleCommand]

    def __call__(self, arguments: list[str]) -> None:
        """Dispatch console arguments to the appropriate command handler.

        Args:
            arguments: Command line arguments including command name and options.

        Raises:
            ValueError: When command name is not recognized.
        """
        command_name: str = arguments[1]

        for command in self.commands:
            if command.name == command_name:
                command(arguments)
                return

        raise ValueError(command_name)
