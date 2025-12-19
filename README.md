# Manga Creator

A Domain-Driven Design (DDD) Python application for processing and creating manga content. This project demonstrates clean architecture principles with a strict layered design.

## Tech Stack

- **Language:** Python 3.14+
- **Build System:** Docker & Docker Compose
- **Testing:** pytest 9.0+
- **Code Quality:**
  - **Linting & Formatting:** Ruff (strict mode)
  - **Type Checking:** Pyright (strict mode)
- **Package Manager:** setuptools

## Project Structure

The application follows a **clean layered architecture** with clear dependency flow:

```
src/
├── domain/              # Business logic layer (core)
│   ├── MangaPage.py    # Value objects and entities
│   └── __init__.py
├── application/        # Use cases and DTOs
│   └── __init__.py
├── infrastructure/     # External service implementations
│   └── __init__.py
├── interface/         # CLI and user-facing layer
│   └── __init__.py
└── __init__.py
```

### Dependency Flow

All dependencies point **inward** toward the domain layer:

```
Interface Layer (CLI)
    ↓``
Application Layer (Use Cases)``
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
make build      # Build the Docker image
make up         # Start the application
make shell      # Enter the container shell
make test       # Run all tests
make down       # Stop and clean up services
make quality    # Runs: format → type-check → test
make clean      # Remove Python cache files and orphaned containers
make format     # Auto-format code with Ruff
make lint       # Check for style violations with Ruff
make type-check # Run static type analysis with Pyright
```
