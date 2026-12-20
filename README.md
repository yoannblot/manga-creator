# Manga Creator

A Domain-Driven Design (DDD) Python application for building manga volumes from scanned chapters. This project demonstrates clean architecture principles with a strict layered design and comprehensive type safety.

## Features

- **Volume Building**: Turn a directory of scanned chapters into a CBZ file readable on a Kobo, refusing it if a page or a chapter is missing
- **Volume Import**: Tidy up local scans (directory or CBZ) into one verified directory, resuming where it stopped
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
    │   ├── manga_volume.py             # MangaVolume and its completeness check
    │   ├── page_image.py               # Image of a page
    │   ├── chapter_source.py           # Port: where chapters are read from
    │   ├── chapter_source_strategy.py  # Strategy choosing the source from its format
    │   ├── cover_image.py              # Cover of a volume
    │   ├── volume_exporter.py          # Port: how a volume is written
    │   ├── archive_extractor_repository.py  # Archive extraction interface
    │   ├── archive_extractor_strategy.py    # Strategy for archive extraction
    │   ├── file_repository.py          # File handling interface
    │   └── __init__.py
    ├── application/                     # Use cases and orchestration
    │   ├── common/
    │   │   └── command.py              # Command base class (CQRS pattern)
    │   ├── build_volume.py             # Command handler building a volume
    │   ├── import_volume.py            # Command handler importing local scans
    │   ├── extract_pages_from_archive.py   # Command handler for archive extraction
    │   └── __init__.py
    ├── infrastructure/                  # Implementations and external services
    │   ├── di/
    │   │   └── container.py            # Dependency injection container
    │   ├── directory_chapter_source.py # ChapterSource: one sub-directory per chapter
    │   ├── cbz_chapter_source.py       # ChapterSource: CBZ archive
    │   ├── chapter_tree.py             # Layout shared by both sources
    │   ├── cbz_volume_exporter.py      # VolumeExporter: CBZ file
    │   ├── path_file_repository.py     # File path repository implementation
    │   └── __init__.py
    ├── interface/                       # CLI and user-facing layer
    │   ├── console/
    │   │   ├── build_volume_command.py  # CLI command to build a volume
    │   │   ├── import_volume_command.py # CLI command to import local scans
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

### Import local scans

```bash
make import SOURCE=~/scans/op-106 TITLE="One Piece" VOLUME=106 OUTPUT=~/Mangas
```

`SOURCE` is a directory or a CBZ archive with one sub-directory per chapter, named as for `build-volume` below,
and an optional `cover.jpg`. `OUTPUT` defaults to the directory containing `SOURCE`.

```
~/Mangas/One Piece - T106/
├── one-piece-t106.json   # chapters and their number of pages
├── cover.jpg
└── 1066/001.jpg, 002.jpg…
```

Run it again at any time: it stops if the volume is complete (only refreshing the manifest), otherwise it only
imports what is missing.
Images keep their format. The result can be given to `build-volume`, which leaves the cover out.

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

- **MangaPage**: Value object identifying a page by its number
- **MangaChapter**: Domain entity representing a complete chapter
  - Validates page sequences
  - Identifies missing pages
  - Immutable and testable

### Application Layer (`src/application/`)

Orchestrates domain logic, following CQRS:

- **BuildVolumeCommandHandler**: reads chapters from a `ChapterSource`, checks that the volume is complete,
  then hands it to a `VolumeExporter`

- **ImportVolumeCommandHandler**: selects a `ChapterSource` with `ChapterSourceStrategy`, compares it with what is
  already imported, then writes the missing files and the manifest of the result

### Infrastructure Layer (`src/infrastructure/`)

Concrete implementations of domain contracts:

- **DirectoryChapterSource**: reads one sub-directory per chapter, rejects ambiguous names
- **CbzChapterSource**: reads the same layout from a CBZ archive
- **CbzVolumeExporter**: writes a CBZ file

### Interface Layer (`src/interface/`)

CLI commands that delegate to application layer:

- **ImportVolumeConsoleCommand**, **BuildVolumeConsoleCommand**: parse arguments, print the result or the problems found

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
