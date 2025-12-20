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
make quality    # Run all checks: format → type-check → test (recommended before commits)
make test       # Run test suite with pytest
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

### Domain Modeling Patterns

#### Value Objects
Immutable objects representing domain concepts without identity:
```python
@dataclass(frozen=True)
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

- **Python Version:** 3.14+ (specified in `Dockerfile` and `pyproject.toml`)
- **Container Runtime:** Docker with docker-compose
- **Development Workflow:** All work happens inside container via `make shell` or `docker-compose run`
- **Dependencies:** Managed in `pyproject.toml` as optional dev dependencies

## Important Notes

- **Docker is required:** Do not try to run Python directly on host
- **Immutable by default:** Use `frozen=True` for value objects
- **No framework code in domain:** Domain must remain clean and testable
- **Type hints are mandatory:** Strict mode means no implicit `Any`
