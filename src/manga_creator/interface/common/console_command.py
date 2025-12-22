"""Abstract base class for console command implementations."""

from abc import ABC, abstractmethod


class ConsoleCommand(ABC):
    """Abstract base class for console commands.

    Defines the contract for CLI command implementations that can be called
    with command-line arguments.
    """

    name: str

    @abstractmethod
    def __call__(self, arguments: list[str]) -> None:
        """Execute the command with the provided arguments.

        Args:
            arguments: List of command-line arguments passed to the command.
        """
