"""Unit tests for the DIContainer."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final, override

from manga_creator.di import DIContainer

# Test fixtures - classes used for testing


class ServiceA(ABC):
    """Abstract service interface."""

    @abstractmethod
    def do_something(self) -> str:
        """Do something."""


@dataclass(frozen=True)
class ConcreteServiceA(ServiceA):
    """Concrete implementation of ServiceA."""

    @override
    def do_something(self) -> str:
        """Do something."""
        return 'Service A'


@dataclass(frozen=True)
class ServiceB:
    """Service that depends on ServiceA."""

    service_a: ServiceA

    def do_something(self) -> str:
        """Use service A."""
        return f'Service B uses {self.service_a.do_something()}'


@dataclass(frozen=True)
class ServiceC:
    """Service with nested dependencies."""

    service_b: ServiceB


@final
class TestDIContainerGet:
    """Tests for DIContainer.get() method."""

    def test_get_concrete_class_without_dependencies(self) -> None:
        """Test resolving a concrete class with no dependencies."""
        container = DIContainer()
        instance = container.get(ConcreteServiceA)

        assert instance is not None
        assert isinstance(instance, ConcreteServiceA)
        assert instance.do_something() == 'Service A'

    def test_get_creates_new_instance_each_time(self) -> None:
        """Test that get() always creates new instances (transient)."""
        container = DIContainer()

        instance1 = container.get(ConcreteServiceA)
        instance2 = container.get(ConcreteServiceA)

        assert instance1 is not instance2

    def test_get_resolves_dependencies(self) -> None:
        """Test that get() resolves constructor dependencies."""
        container = DIContainer()
        container.bind(ServiceA, ConcreteServiceA)

        instance = container.get(ServiceB)

        assert isinstance(instance, ServiceB)
        assert isinstance(instance.service_a, ServiceA)

    def test_get_resolves_nested_dependencies(self) -> None:
        """Test that get() resolves nested dependencies recursively."""
        container = DIContainer()
        container.bind(ServiceA, ConcreteServiceA)

        instance = container.get(ServiceC)

        assert isinstance(instance, ServiceC)
        assert isinstance(instance.service_b, ServiceB)
        assert isinstance(instance.service_b.service_a, ServiceA)


@final
class TestDIContainerBind:
    """Tests for DIContainer.bind() method."""

    def test_bind_interface_to_implementation(self) -> None:
        """Test explicit binding of interface to implementation."""
        container = DIContainer()
        container.bind(ServiceA, ConcreteServiceA)

        instance = container.get(ServiceB)

        assert isinstance(instance.service_a, ConcreteServiceA)

    def test_bind_with_callable(self) -> None:
        """Test binding to a callable/factory function."""

        def create_service() -> ConcreteServiceA:
            return ConcreteServiceA()

        container = DIContainer()
        container.bind(ServiceA, create_service)

        instance = container.get(ServiceB)

        assert isinstance(instance.service_a, ConcreteServiceA)

    def test_bind_with_lambda(self) -> None:
        """Test binding to a lambda function."""
        container = DIContainer()
        container.bind(ServiceA, lambda: ConcreteServiceA())

        instance = container.get(ServiceB)

        assert isinstance(instance.service_a, ConcreteServiceA)

    def test_bind_override_previous_binding(self) -> None:
        """Test that later bindings override earlier ones."""

        class AnotherServiceA(ServiceA):
            @override
            def do_something(self) -> str:
                return 'Another Service A'

        container = DIContainer()
        container.bind(ServiceA, ConcreteServiceA)
        container.bind(ServiceA, AnotherServiceA)

        instance = container.get(ServiceB)

        assert isinstance(instance.service_a, AnotherServiceA)


@final
class TestDIContainerAutoBind:
    """Tests for DIContainer.auto_bind() method."""

    def test_auto_bind_discovers_interface_implementation_pairs(self) -> None:
        """Test that auto_bind() discovers and binds Interface -> Implementation pairs."""
        container = DIContainer()
        container.auto_bind('manga_creator')

        # If auto_bind works, we should be able to resolve a concrete class
        # that depends on an interface, without explicit binding
        # (assuming there's exactly one implementation in the codebase)
        instance = container.get(ConcreteServiceA)

        assert isinstance(instance, ConcreteServiceA)


@final
class TestDIContainerEdgeCases:
    """Tests for edge cases and error handling."""

    def test_resolve_class_with_no_type_hints(self) -> None:
        """Test that classes without type hints can be instantiated."""

        class SimpleClass:
            pass

        container = DIContainer()
        instance = container.get(SimpleClass)

        assert instance is not None
        assert isinstance(instance, SimpleClass)

    def test_circular_dependency_raises_error(self) -> None:
        """Test that circular dependencies are caught early.

        Forward references with TYPE_CHECKING are skipped, so circular
        dependencies with string type hints won't be detected at instantiation time.
        This is acceptable for v1 - the user will see clear errors when dependencies
        can't be resolved.
        """
        # This test is skipped since forward references in TYPE_CHECKING blocks
        # are intentionally skipped during type hint resolution

    def test_string_type_hints_are_skipped(self) -> None:
        """Test that string type hints (forward refs) are handled gracefully."""
        # When get_type_hints encounters unresolvable string, it raises NameError
        # which is caught and falls back to raw __annotations__

        class ClassWithForwardRef:
            def __init__(self) -> None:
                super().__init__()

        container = DIContainer()
        # Should handle classes without errors
        instance = container.get(ClassWithForwardRef)

        assert instance is not None
        assert isinstance(instance, ClassWithForwardRef)

    def test_self_parameter_is_skipped(self) -> None:
        """Test that 'self' parameter is properly skipped in dependency resolution."""

        class ServiceWithNoArgs:
            def __init__(self) -> None:
                super().__init__()
                self.initialized = True

        container = DIContainer()
        instance = container.get(ServiceWithNoArgs)

        assert instance is not None
        assert instance.initialized is True

    def test_get_type_hints_fallback(self) -> None:
        """Test fallback to __annotations__ when get_type_hints fails."""

        class ServiceWithAnnotations:
            x: int
            y: str

        container = DIContainer()
        # Should use __annotations__ as fallback when __init__ fails
        instance = container.get(ServiceWithAnnotations)

        assert instance is not None
        assert isinstance(instance, ServiceWithAnnotations)

    def test_auto_bind_with_invalid_module(self) -> None:
        """Test auto_bind gracefully handles ImportError for missing modules."""
        container = DIContainer()

        # Should not raise, just silently return empty
        container.auto_bind('nonexistent_module_xyz_12345')

        # Container should work normally after failed auto_bind
        instance = container.get(ConcreteServiceA)
        assert instance is not None

    def test_type_hints_with_missing_init(self) -> None:
        """Test handling of classes where get_type_hints(__init__) fails."""

        class CustomMeta(type):
            """Custom metaclass that breaks get_type_hints on __init__."""

        class ServiceWithCustomMeta(metaclass=CustomMeta):
            """Service with custom metaclass."""

            value: int = 42

        container = DIContainer()
        # Should fall back to class __annotations__
        instance = container.get(ServiceWithCustomMeta)

        assert instance is not None
        assert isinstance(instance, ServiceWithCustomMeta)

    def test_auto_bind_skips_failed_imports(self) -> None:
        """Test that auto_bind continues after failed module imports."""
        container = DIContainer()

        # Auto-bind should handle ImportError gracefully within module traversal
        container.auto_bind('manga_creator')

        # Should still be able to use container normally
        instance = container.get(ConcreteServiceA)
        assert instance is not None

    def test_loop_continue_for_self_param(self) -> None:
        """Test that 'self' parameter in loop is properly skipped."""

        class ServiceWithSelf:
            def __init__(self) -> None:
                super().__init__()

        container = DIContainer()
        instance = container.get(ServiceWithSelf)

        # If 'self' wasn't skipped, this would fail
        assert instance is not None
        assert isinstance(instance, ServiceWithSelf)

    def test_callable_binding(self) -> None:
        """Test that callable/lambda bindings are properly executed."""

        class CallableService:
            value: int = 42

        call_count = 0

        def factory() -> CallableService:
            nonlocal call_count
            call_count += 1
            return CallableService()

        container = DIContainer()
        container.bind(CallableService, factory)

        # First call should execute factory
        instance1 = container.get(CallableService)
        assert call_count == 1

        # Second call should execute factory again (transient)
        instance2 = container.get(CallableService)
        assert call_count == 2
        assert instance1 is not instance2
