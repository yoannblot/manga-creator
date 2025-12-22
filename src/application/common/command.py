"""Common CQRS command interfaces and handlers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    """Base class for all commands (write operations)."""


@dataclass(frozen=True)
class CommandHandler[TCommand: Command](ABC):
    """Abstract base class for command handlers.

    Handlers execute commands for side effects (write operations).
    Commands do not return data - they modify state only.
    """

    @abstractmethod
    def handle(self, command: TCommand) -> None:
        """Execute the command.

        Args:
            command: The command to execute.
        """
        ...
