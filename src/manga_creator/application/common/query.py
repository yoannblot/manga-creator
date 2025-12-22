"""Common CQRS query interfaces and handlers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Query:
    """Base class for all queries.

    Queries are immutable data objects representing read operations.
    """


@dataclass(frozen=True)
class QueryResponse:
    """Base class for all query responses.

    Responses are immutable data objects containing query results.
    """


@dataclass(frozen=True)
class QueryHandler[TQuery: Query, TQueryResponse: QueryResponse](ABC):
    """Abstract base class for query handlers.

    Handlers execute queries and return responses.
    Generic type parameters bind specific Query types to their Response types.
    """

    @abstractmethod
    def handle(self, query: TQuery) -> TQueryResponse:
        """Execute the query and return a response.

        Args:
            query: The query to execute.

        Returns:
            The query response.
        """
        ...
