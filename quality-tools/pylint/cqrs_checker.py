"""Pylint plugin to enforce CQRS architectural rules.

This checker enforces that Query, QueryResponse, and QueryHandler subclasses:
1. Are marked with @final decorator (prevents multi-level inheritance)
2. Do not define new methods (only overrides allowed)
3. Have all attributes annotated with Final[] (QueryHandler only)
"""

from typing import Final

from astroid import nodes
from pylint.checkers import BaseChecker


class CQRSArchitectureChecker(BaseChecker):
    """Enforces CQRS architectural constraints on application layer classes."""

    name: Final[str] = 'cqrs-architecture'
    priority: Final[int] = -1  # Run after type inference

    msgs = {
        'C9001': (
            "CQRS class '%s' must be decorated with @final",
            'cqrs-missing-final',
            'Query, QueryResponse, and QueryHandler subclasses must be marked @final '
            'to prevent multi-level inheritance hierarchies.',
        ),
        'C9002': (
            "CQRS class '%s' defines new method '%s' (only overrides allowed)",
            'cqrs-new-method',
            'Query, QueryResponse, and QueryHandler subclasses cannot add new methods. '
            'Only method overrides from parent classes are permitted.',
        ),
        'C9003': (
            "QueryHandler attribute '%s' must be annotated with Final[%s]",
            'cqrs-mutable-attribute',
            'QueryHandler attributes must be annotated with Final[] to ensure immutability '
            'as required by frozen dataclass semantics.',
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Visit class definitions and check CQRS rules."""
        is_cqrs, base_name = self._is_cqrs_class(node)

        if not is_cqrs:
            return

        # Rule 1: Must have @final decorator
        if not self._has_final_decorator(node):
            self.add_message(
                'cqrs-missing-final',
                node=node,
                args=(node.name,),
            )

        # Rule 2: No new methods (only overrides)
        parent_methods = self._get_parent_methods(node)
        self._check_new_methods(node, parent_methods)

        # Rule 3: QueryHandler attributes must be Final[]
        if base_name == 'QueryHandler':
            self._check_mutable_attributes(node)

    def _is_cqrs_class(self, node: nodes.ClassDef) -> tuple[bool, str | None]:
        """Check if class directly inherits from Query/QueryResponse/QueryHandler.

        Returns:
            (is_cqrs_class, base_class_name) where base_class_name is one of:
            'Query', 'QueryResponse', 'QueryHandler', or None
        """
        CQRS_BASES: Final = {'Query', 'QueryResponse', 'QueryHandler'}

        for base in node.bases:
            # Direct inheritance: class MyQuery(Query)
            if isinstance(base, nodes.Name) and base.name in CQRS_BASES:
                return True, base.name

            # Generic inheritance: class Handler(QueryHandler[Q, R])
            if isinstance(base, nodes.Subscript):
                if isinstance(base.value, nodes.Name) and base.value.name in CQRS_BASES:
                    return True, base.value.name

        return False, None

    def _has_final_decorator(self, node: nodes.ClassDef) -> bool:
        """Check if class is decorated with @final."""
        if not node.decorators:
            return False

        for decorator in node.decorators.nodes:
            # @final
            if isinstance(decorator, nodes.Name) and decorator.name == 'final':
                return True
            # @typing.final
            if isinstance(decorator, nodes.Attribute) and decorator.attrname == 'final':
                return True

        return False

    def _get_parent_methods(self, node: nodes.ClassDef) -> set[str]:
        """Collect all method names from parent classes."""
        parent_methods: set[str] = set()

        for base in node.bases:
            try:
                # Resolve base class to ClassDef (handles imports)
                for inferred_base in base.infer():
                    if isinstance(inferred_base, nodes.ClassDef):
                        for name, members in inferred_base.locals.items():
                            # Check if any member is a method (including abstract methods)
                            if any(isinstance(m, nodes.FunctionDef) for m in members):
                                parent_methods.add(name)
                        # Also check MRO (Method Resolution Order) for inherited methods
                        for ancestor in inferred_base.mro()[1:]:
                            if ancestor.name == 'object':
                                continue
                            for name, members in ancestor.locals.items():
                                if any(isinstance(m, nodes.FunctionDef) for m in members):
                                    parent_methods.add(name)
            except Exception:  # pylint: disable=broad-except
                # Type inference can fail - fail safely
                continue

        return parent_methods

    def _check_new_methods(
        self, node: nodes.ClassDef, parent_methods: set[str]
    ) -> None:
        """Check for methods that aren't overrides."""
        for name, members in node.locals.items():
            # Allow dunder methods (__init__, __str__, etc.)
            if name.startswith('__') and name.endswith('__'):
                continue

            # Allow 'handle' method (abstract method in QueryHandler that should be overridden)
            if name == 'handle':
                continue

            # Check each member
            for member in members:
                if isinstance(member, nodes.FunctionDef):
                    # If method name not in parent, it's a new method
                    if name not in parent_methods:
                        self.add_message(
                            'cqrs-new-method',
                            node=member,
                            args=(node.name, name),
                        )

    def _check_mutable_attributes(self, node: nodes.ClassDef) -> None:
        """Check that QueryHandler attributes use Final[] annotation."""
        # Iterate over class annotations
        if hasattr(node, 'locals'):
            for name, members in node.locals.items():
                # Skip private attributes
                if name.startswith('_'):
                    continue

                for member in members:
                    if isinstance(member, nodes.AssignName):
                        # Get annotation from AnnAssign parent
                        parent = member.parent
                        if isinstance(parent, nodes.AnnAssign) and parent.annotation:
                            annotation = parent.annotation

                            # Check if Final[...]
                            if not self._is_final_annotation(annotation):
                                type_name = self._get_annotation_name(annotation)
                                self.add_message(
                                    'cqrs-mutable-attribute',
                                    node=member,
                                    args=(name, type_name),
                                )

    def _is_final_annotation(self, annotation: nodes.NodeNG) -> bool:
        """Check if annotation is Final[Type]."""
        # Final[Type]
        if isinstance(annotation, nodes.Subscript):
            value = annotation.value
            if isinstance(value, nodes.Name) and value.name == 'Final':
                return True
            if isinstance(value, nodes.Attribute) and value.attrname == 'Final':
                return True

        return False

    def _get_annotation_name(self, annotation: nodes.NodeNG) -> str:
        """Extract readable type name from annotation node."""
        if isinstance(annotation, nodes.Name):
            return annotation.name
        if isinstance(annotation, nodes.Attribute):
            return annotation.attrname
        return 'UnknownType'


def register(linter: object) -> None:
    """Required function to register the checker with Pylint."""
    linter.register_checker(CQRSArchitectureChecker(linter))
