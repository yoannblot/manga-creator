"""Lightweight, type-hint-based dependency injection container."""

import importlib
import inspect
import typing
from pathlib import Path
from types import ModuleType
from typing import Any, TypeVar

from manga_creator.interface.console.common.console_command import ConsoleCommand

T = TypeVar('T')


class DIContainer:
    """Simple DI container with type-hint-based auto-resolution.

    Features:
    - Resolves dependencies using type hints from constructors
    - Explicit binding for multiple implementations
    - Auto-discovery of Interface -> Implementation pairs
    - Transient instances only (always creates new)
    """

    def __init__(self) -> None:
        """Initialize the DI container with an empty binding dictionary."""
        super().__init__()
        self._bindings: dict[type, Any] = {}

    def get(self, service_type: type[T]) -> T:
        """Resolve and create an instance of the requested service.

        If a binding exists, uses the bound implementation. Otherwise, uses the type itself.
        Dependencies are resolved recursively via type hints.

        Args:
            service_type: The type to resolve.

        Returns:
            An instance of the requested type with all dependencies resolved.

        Raises:
            RecursionError: If circular dependencies are detected.
            TypeError: If dependencies cannot be resolved.
        """
        impl_type = self._bindings.get(service_type, service_type)
        return self._create_instance(impl_type)

    def bind(self, interface: type, implementation: type | Any) -> None:
        """Bind an interface to a specific implementation.

        Args:
            interface: The interface or service type to bind.
            implementation: The implementation type or callable that creates the instance.
        """
        self._bindings[interface] = implementation

    def auto_bind(self, module_path: str) -> None:
        """Auto-discover and bind Interface -> Implementation pairs.

        Scans all modules in the given path and:
        1. Finds all abstract base classes (interfaces)
        2. For each interface, finds concrete implementations
        3. Auto-binds if exactly one implementation exists
        4. Warns if multiple implementations found (require explicit binding)

        Args:
            module_path: Dotted module path to scan (e.g., 'manga_creator')
        """
        modules = self._discover_modules(module_path)
        interfaces = self._find_interfaces(modules)

        for interface in interfaces:
            implementations = self._find_implementations(interface, modules)

            if len(implementations) == 1:
                self.bind(interface, implementations[0])

    def get_all_console_commands(self) -> list[ConsoleCommand]:
        """Get all bound classes that implement the ConsoleCommand protocol.

        Returns:
            List of classes that implement ConsoleCommand.
        """
        return [dependency for dependency in self._bindings if isinstance(dependency, ConsoleCommand)]

    def _create_instance(self, impl_type: type[T] | Any) -> T:
        """Create an instance by resolving its dependencies.

        Uses type hints from the constructor to recursively resolve all dependencies.

        Args:
            impl_type: The type to instantiate (or a callable).

        Returns:
            An instance with all dependencies resolved.
        """
        if callable(impl_type) and not isinstance(impl_type, type):
            return impl_type()  # type: ignore

        type_hints = typing.get_type_hints(impl_type.__init__)
        type_hints.pop('return', None)

        dependencies = {}
        for param_name, param_type in type_hints.items():
            actual_type = param_type
            origin = typing.get_origin(param_type)
            if origin is not None:
                args = typing.get_args(param_type)
                if args:
                    actual_type = args[0]

            dependencies[param_name] = self.get(actual_type)

        return impl_type(**dependencies)  # type: ignore

    def _discover_modules(self, module_path: str) -> list[ModuleType]:
        """Discover all modules in a given package path.

        Args:
            module_path: Dotted module path (e.g., 'manga_creator')

        Returns:
            List of module objects.
        """
        modules: list[ModuleType] = []

        try:
            root_module = importlib.import_module(module_path)
        except ImportError:
            return modules

        root_path = Path(root_module.__path__[0])

        for py_file in root_path.rglob('*.py'):
            if py_file.name == '__init__.py':
                continue

            relative_path = py_file.relative_to(root_path.parent)
            module_name = str(relative_path.with_suffix('')).replace('/', '.').replace('\\', '.')
            module = importlib.import_module(module_name)
            modules.append(module)

        return modules

    def _find_interfaces(self, modules: list[ModuleType]) -> list[type]:
        """Find all abstract base classes (interfaces) in modules.

        Args:
            modules: List of modules to scan.

        Returns:
            List of abstract base class types.
        """
        interfaces: list[type] = []

        for module in modules:
            for _name, obj in inspect.getmembers(module, inspect.isclass):
                if not inspect.isabstract(obj):
                    continue
                if obj.__module__ != module.__name__:
                    continue

                interfaces.append(obj)

        return interfaces

    def _find_implementations(self, interface: type, modules: list[ModuleType]) -> list[type]:
        """Find all concrete implementations of an interface.

        Args:
            interface: The abstract interface type.
            modules: List of modules to scan.

        Returns:
            List of concrete implementation types.
        """
        implementations: list[type] = []

        for module in modules:
            for _name, obj in inspect.getmembers(module, inspect.isclass):
                if (
                    not issubclass(obj, interface)
                    or inspect.isabstract(obj)
                    or obj is interface
                    or obj.__module__ != module.__name__
                ):
                    continue

                implementations.append(obj)

        return implementations
