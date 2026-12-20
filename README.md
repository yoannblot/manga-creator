# Manga Creator

A Domain-Driven Design (DDD) Python application for managing manga chapters and identifying missing pages. This project demonstrates clean architecture principles with a strict layered design and comprehensive type safety.

## Features

- **Missing Pages Detection**: Scan manga chapters to identify missing page numbers
- **Volume Building**: Turn a directory of scanned chapters into a CBZ file readable on a Kobo
- **Chapter Management**: Process and validate manga chapter structure
- **CLI Interface**: Command-line tools for manga operations
- **Strict Type Safety**: 100% type coverage with Pyright strict mode
- **Comprehensive Testing**: Unit and integration tests with pytest
- **Clean Architecture**: Domain-Driven Design with strict layered separation

## Tech Stack

- **Language:** Python 3.15+
- **Build System:** Docker & Docker Compose
- **Testing:** pytest 9.0+
- **Code Quality:**
  - **Linting & Formatting:** Ruff (strict mode, 120 char line length)
  - **Type Checking:** Pyright (strict mode, zero tolerance for Any)
- **Package Manager:** uv (for dependency management)

## Project Structure

The application follows a **clean layered architecture** with inward-pointing dependencies:

```
src/
└── manga_creator/
    ├── domain/                          # Business logic (core - zero external dependencies)
    │   ├── manga_page.py               # MangaPage value object for page identification
    │   ├── manga_chapter.py            # MangaChapter domain entity
    │   ├── manga_chapter_repository.py # Repository interface (domain contract)
    │   ├── archive_extractor_repository.py  # Archive extraction interface
    │   ├── archive_extractor_strategy.py    # Strategy for archive extraction
    │   ├── file_repository.py          # File handling interface
    │   └── __init__.py
    ├── application/                     # Use cases and orchestration
    │   ├── common/
    │   │   ├── command.py              # Command base class (CQRS pattern)
    │   │   └── query.py                # Query base class (CQRS pattern)
    │   ├── get_missing_pages.py        # Query handler for finding missing pages
    │   ├── extract_pages_from_archive.py   # Command handler for archive extraction
    │   └── __init__.py
    ├── infrastructure/                  # Implementations and external services
    │   ├── di/
    │   │   └── container.py            # Dependency injection container
    │   ├── file_manga_chapter_repository.py  # File-based chapter repository
    │   ├── path_file_repository.py     # File path repository implementation
    │   └── __init__.py
    ├── interface/                       # CLI and user-facing layer
    │   ├── console/
    │   │   ├── get_missing_pages_command.py        # CLI command for missing pages
    │   │   └── extract_pages_from_archive_command.py   # CLI command for extraction
    │   └── __init__.py
    └── __init__.py

tests/
├── di/                              # Dependency injection tests
│   └── test_container.py            # DI container tests
├── unit/                            # Unit tests for isolated components
│   └── manga_creator/
│       ├── domain/                  # Domain logic tests
│       └── application/             # Use case tests
├── integration/                     # Integration tests
│   └── manga_creator/
│       ├── infrastructure/          # Repository implementation tests
│       └── interface/
│           └── console/             # CLI command tests
└── test_doubles.py                  # Test fixtures and fake implementations
```

### Dependency Flow

All dependencies point **inward** toward the domain layer:

```
Interface Layer (CLI)
    ↓
Application Layer (Use Cases)
    ↓
Domain Layer (Business Logic)
    ↓
Infrastructure Layer (Implementations)
```

**Key Rule:** The Domain layer has NO dependencies on other layers.

## Getting Started

### Prerequisites

- Docker & Docker Compose installed

### Quick Start

```bash
make build      # Build Docker image
make quality    # Format, type-check, and test (run before commits!)
make test       # Run tests only
make down       # Stop and clean up
```

### Common Commands

```bash
make shell      # Enter container shell for interactive work
make format     # Auto-format code with Ruff
make lint       # Check code style (read-only)
make type-check # Run type checking with Pyright
make mutation   # Mutation testing with mutmut: fails if one mutant survives
make -j4 check  # All read-only checks in parallel (what the CI runs)
```

See the [Makefile](Makefile) for all available commands.

### Build a volume

Put one sub-directory per chapter; directory and file names must end with their number:

```
~/Mangas/Dr. Stone 1/
├── Chapitre 1/001.jpg, 002.jpg…
└── Chapitre 2/001.jpg, 002.jpg…
```

```bash
docker compose run --rm -v ~/Mangas:/data app python console.py build-volume "Dr. Stone" 1 "/data/Dr. Stone 1" /data/ebooks
```

This writes `~/Mangas/ebooks/Dr. Stone - Tome 01.cbz`. Nothing is written if a chapter or a page is missing.
Accepted images: jpg, jpeg, png, webp. Keep the output directory outside the volume directory.

To support another storage or e-book format, implement the `ChapterSource` or `VolumeExporter` port
and bind it in `config_di.py`.

## Architecture Details

### Domain Layer (`src/domain/`)

Pure business logic with **zero external dependencies**:

- **MangaPage**: Value object for identifying pages by filename
  ```python
  @dataclass(frozen=True)
  class MangaPage:
      filename: str

      def number(self) -> int:
          """Extract page number from filename."""
  ```

- **MangaChapter**: Domain entity representing a complete chapter
  - Validates page sequences
  - Identifies missing pages
  - Immutable and testable

### Application Layer (`src/application/`)

Orchestrates domain logic using CQRS query pattern:

- **GetMissingPagesQuery**: Request object defining the operation
- **GetMissingPagesQueryHandler**: Use case handler that:
  - Accepts a directory path
  - Loads the chapter via repository interface
  - Returns missing page numbers

### Infrastructure Layer (`src/infrastructure/`)

Concrete implementations of domain contracts:

- **FileMangaChapterRepository**: File-based chapter loader
  - Reads directory contents
  - Creates MangaPage objects from filenames
  - Satisfies the domain repository interface

### Interface Layer (`src/interface/`)

CLI commands that delegate to application layer:

- **GetMissingPagesCommand**: Command class with dependency injection
  - Receives handler via constructor
  - Parses CLI arguments
  - Displays results to user

## Testing

The project includes comprehensive tests at multiple levels:

```bash
# Run all tests
make test

# Run specific test file
docker-compose run --rm app pytest tests/unit/manga_creator/domain/test_manga_page.py -v

# Run specific test
docker-compose run --rm app pytest tests/unit/manga_creator/domain/test_manga_page.py::TestMangaPage::test_number_extracts_integer_from_filename -v
```

**Test structure:**
- **Unit tests** (`tests/unit/manga_creator/`): Domain and application logic in isolation
- **Integration tests** (`tests/integration/manga_creator/`): Repository and CLI command behavior with real file I/O
- **DI Tests** (`tests/di/`): Dependency injection container configuration

## Code Quality Standards

All code must adhere to:

- ✅ **Type Safety**: Pyright strict mode (no implicit `Any`)
- ✅ **Style**: Ruff with 120 character line length, Google-style docstrings
- ✅ **Testing**: All public code paths covered by tests
- ✅ **Architecture**: Strict layered dependencies enforced with import-linter
  - Domain layer: ZERO dependencies on other layers
  - Application layer: No dependencies on infrastructure or interface
  - Infrastructure layer: No dependencies on interface

The `make layer-check` command validates architecture contracts using import-linter, ensuring no circular dependencies or layer violations can slip through.

Run `make quality` before committing to ensure compliance.
