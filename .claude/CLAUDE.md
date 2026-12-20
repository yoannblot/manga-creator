# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Quick Reference Commands

### Build & Setup
```bash
make build      # Build Docker image
make up         # Start containers (detached)
make down       # Stop and clean up containers
make shell      # Enter container shell for interactive work
```

### Development Workflow
```bash
make format     # Auto-format code with Ruff (fixes style issues)
make lint       # Check code style with Ruff (does not fix)
make type-check # Run Pyright strict type checking
make quality    # Run all checks: format → fix → check (recommended before commits)
make test       # Run test suite with pytest
make mutation   # Mutation testing (mutmut): no surviving mutant allowed in domain/application/infrastructure
make -j4 check  # All read-only checks in parallel (what the CI runs)
make clean      # Remove cache files and stop containers
```

### Single Test Execution
```bash
docker-compose run --rm app pytest tests/unit/domain/test_manga_page.py -v
docker-compose run --rm app pytest tests/unit/domain/test_manga_page.py::test_number_extracts_integer_from_filename -v
```

## Code Architecture

### Layered Design (Strict Dependency Flow)

The project follows **Domain-Driven Design (DDD)** with a clean layered architecture. Dependencies flow **inward only** toward the domain layer:

```
Interface Layer (CLI, HTTP)
    ↓
Application Layer (Use Cases, Commands, Queries)
    ↓
Domain Layer (Business Logic, Entities, Value Objects)
    ↓
Infrastructure Layer (Database, Repositories, External Services)
```

**Critical Rule:** The Domain layer has **zero dependencies** on other layers. This ensures domain logic remains pure, testable, and framework-agnostic.

### Layer Responsibilities

#### `src/domain/` - Business Logic Core
- Contains pure domain models, value objects, and entities
- No imports from infrastructure, application, or interface layers
- No database, web framework, or external service knowledge
- Examples: `MangaPage` value object

#### `src/application/` - Use Cases
- Orchestrates domain models to fulfill business requirements
- Contains commands and queries (CQRS pattern ready)
- Depends on domain repositories (interfaces only, not implementations)
- DTOs for data transformation between layers

#### `src/infrastructure/` - Persistence & External Services
- Database models, migrations, and persistence implementations
- Repository implementations that satisfy domain interfaces
- Event buses, external service integrations
- No domain logic—only technical implementation details

#### `src/interface/` - User-Facing Layer
- CLI commands and HTTP/API endpoints
- Request validation and response formatting
- Delegates all business logic to application layer
- Framework-specific code (Flask, Click, etc.)
- Entry points that wire up dependencies and call application layer

### Domain Modeling Patterns

#### Value Objects
Immutable objects representing domain concepts without identity:
```python
@dataclass(frozen=True)
@final
class MangaPage:
    """Immutable value object for manga page identification."""
    filename: str

    def number(self) -> int:
        """Extract page number from filename."""
        name_without_extension = Path(self.filename).stem
        return int(name_without_extension)
```

Use `frozen=True` to enforce immutability. Value objects are compared by their field values, not identity.

## Quality Standards

### Type Checking (Strict Mode)
- **Tool:** Pyright in strict mode (`pyrightconfig.json`)
- **All code must pass strict type checking**
- Use type hints on all function parameters and return types
- Avoid `Any` unless absolutely necessary
- Configure: `pyrightconfig.json`

### Code Style & Linting
- **Tool:** Ruff (line length: 120 characters)
- **Docstring convention:** Google style
- **Import sorting:** Automatic with Ruff
- **Security checks:** Enabled (S rules in `ruff.toml`)
- **Separate test configuration:** `tests/ruff.toml` with relaxed rules for docstrings and assertions
  - Tests are configured to ignore docstring requirements (D100-D106)
  - Tests allow `assert` statements without security warnings (S101)
  - Tests allow unused arguments common in test fixtures (ARG001-ARG002)
- Configure: `ruff.toml` (production), `tests/ruff.toml` (tests)

### Testing
- **Framework:** pytest
- **Test directory structure:** `tests/unit/` and `tests/integration/`
- **Pytest discovery:** Automatic in `tests/` directory
- **Run single test:** `make test` or targeted with pytest directly in container
- Configure: `pyproject.toml`

## Python Version & Environment

- **Python Version:** 3.15+ (specified in `Dockerfile` and `pyproject.toml`)
- **Container Runtime:** Docker with docker-compose
- **Development Workflow:** All work happens inside container via `make shell` or `docker-compose run`
- **Dependencies:** Managed in `pyproject.toml` as optional dev dependencies

## CLI Command Pattern

CLI commands in `src/interface/console/` follow a dependency injection pattern:

### Command Structure

```python
from dataclasses import dataclass
from typing import final

from application.chapter.get_missing_pages import GetMissingPagesQueryHandler

@dataclass(frozen=True)
@final
class GetMissingPagesCommand:
    """CLI command to retrieve missing pages in a manga chapter."""

    handler: GetMissingPagesQueryHandler

    def __call__(self, arguments: list[str]) -> None:
        """Execute the missing pages command with directory path from CLI arguments."""
        if len(arguments) < 2:
            print('Usage: python src/interface/console/get_missing_pages_command.py <directory_path>')
            sys.exit(1)

        directory_path: str = arguments[1]
        response = self.handler.handle(GetMissingPagesQuery(directory_path))

        if not response.missing_pages:
            print('chapter complete')
        else:
            pages_str = ', '.join(str(page) for page in response.missing_pages)
            print(f'chapter is missing pages: {pages_str}')


if __name__ == '__main__':
    # Wire up dependencies at entry point
    handler = GetMissingPagesQueryHandler(FileMangaChapterRepository())
    command = GetMissingPagesCommand(handler)
    command(sys.argv)
```

### Key Patterns

1. **Immutable Command Class**: Use `@dataclass(frozen=True)` to make commands immutable
2. **Dependency Injection**: Inject handlers through constructor, not `__init__`
3. **Callable Interface**: Implement `__call__()` to make command instances callable
4. **Argument Parsing**: Keep argument parsing and validation in the command
5. **Delegation**: Delegate business logic to application layer handlers
6. **Error Handling**: Use `sys.exit()` with appropriate exit codes for errors

### Why This Pattern

- **Testable**: Mock handlers in tests easily
- **Type-safe**: Full type hints including `__call__` signature
- **Immutable**: Frozen dataclass prevents accidental state mutations
- **Clean Separation**: CLI concerns separate from business logic
- **Reusable**: Same handler can be used by HTTP endpoints or other interfaces

## Testing CLI Commands

### Capturing Standard Output

Use pytest's `capsys` fixture to assert on printed output:

```python
def test_it_prints_chapter_complete(self, capsys: pytest.CaptureFixture[str]) -> None:
    self.sut(['get_missing_pages_command', 'fake_path'])
    captured = capsys.readouterr()
    assert 'chapter complete' in captured.out
```

**Key points:**
- `capsys: pytest.CaptureFixture[str]` - Type hint for pytest fixture
- `capsys.readouterr()` - Returns object with `.out` and `.err` attributes
- `.out` contains stdout, `.err` contains stderr

### Testing Exit Codes

Use `pytest.raises(SystemExit)` to test exit behavior:

```python
def test_it_exits_when_path_is_not_given(self, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        self.sut(['get_missing_pages_command'])

    assert exc_info.value.code == 1
```

**Important:** Keep the `with` block minimal - only the code that raises the exception. Assertions go **outside** the block.

### Complete Command Test Example

```python
from typing import final

import pytest

from application.chapter.get_missing_pages import GetMissingPagesQueryHandler
from interface.console.get_missing_pages_command import GetMissingPagesCommand
from tests.test_doubles import FakeMangaChapterRepository


@final
class TestGetMissingPagesCommand:
    sut: GetMissingPagesCommand

    def setup_method(self) -> None:
        # Inject test double repository
        self.sut = GetMissingPagesCommand(GetMissingPagesQueryHandler(FakeMangaChapterRepository()))

    def test_it_exits_when_path_is_not_given(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as exc_info:
            self.sut(['get_missing_pages_command'])
        assert exc_info.value.code == 1

    def test_it_prints_chapter_complete(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['get_missing_pages_command', 'fake_path'])
        captured = capsys.readouterr()
        assert 'chapter complete' in captured.out

    def test_it_prints_missing_pages(self, capsys: pytest.CaptureFixture[str]) -> None:
        self.sut(['get_missing_pages_command', 'missing-1'])
        captured = capsys.readouterr()
        assert 'chapter is missing pages: 1' in captured.out
```

### Test Doubles

Use **fakes** (working implementations with test data) not mocks:

```python
class FakeMangaChapterRepository(MangaChapterRepository):
    """Working repository with hardcoded test data."""

    def get_chapter_number(self, directory_path: str) -> int:
        if directory_path == 'missing-1':
            return 1
        raise InvalidChapterNumberException(f"Unknown directory: {directory_path}")

    def get_pages(self, directory_path: str) -> list[MangaPage]:
        if directory_path == 'missing-1':
            return [MangaPage('2.jpg')]  # Missing page 1
        return []
```

## Important Notes

- **Docker is required:** Do not try to run Python directly on host
- **Immutable by default:** Use `frozen=True` for value objects and commands
- **No framework code in domain:** Domain must remain clean and testable
- **Type hints are mandatory:** Strict mode means no implicit `Any`
- **Test fixtures need types:** Always annotate pytest fixtures like `capsys: pytest.CaptureFixture[str]`
- **Dependency injection over construction:** Inject at command creation time, not inside `__call__()`
