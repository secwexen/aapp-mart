# Modules and Dependencies

This document describes the third-party dependencies declared by AAPP-MART and their intended roles within the project.

Dependencies are divided into runtime dependencies and development dependencies according to their declaration in `pyproject.toml`.

The presence of a dependency does not necessarily mean that every capability it supports has been implemented, trained, or integrated into AAPP-MART.

## Core Analytics and Graph Processing

- **NetworkX** - Graph representation, traversal, and graph analysis.
- **NumPy** - Numerical computing and array operations.
- **SciPy** - Scientific computing and mathematical operations.
- **Pandas** - Data manipulation and analysis.
- **Scikit-learn** - Machine learning utilities and predictive modeling.
- **Joblib** - Serialization and persistence of supported Python objects and models.
- **PyTorch** - Tensor computation and deep learning capabilities.
- **Transformers** - Transformer-based machine learning models and utilities.
- **Graphviz** - Graph representation and visualization support.

The availability of these libraries does not imply that all graph-processing, machine learning, or deep learning capabilities are currently implemented or integrated into the prediction pipeline.

## API and Application Server

- **FastAPI** - Framework for building APIs.
- **Uvicorn** - ASGI server for running the API.
- **Gunicorn** - Application server for supported deployment configurations.
- **AnyIO** - Asynchronous I/O support.
- **Sniffio** - Asynchronous environment detection.

These dependencies support application initialization, API execution, and asynchronous application workflows.

## Data Validation and Configuration

- **Pydantic** - Data validation, settings management, and schema definition.
- **PyYAML** - YAML parsing and serialization.
- **Python-dotenv** - Loading configuration values from environment files.
- **Orjson** - High-performance JSON serialization and deserialization.

These libraries support structured data validation, configuration management, and serialization.

## Networking and External Data Sources

- **HTTPX** - HTTP client functionality, including asynchronous communication.
- **Requests** - HTTP communication with external services.

These dependencies provide HTTP communication capabilities where required by implemented functionality.

Their presence does not imply that external vulnerability databases, threat intelligence feeds, network scanning, or network-based security assessments are currently implemented.

## CLI and Visualization

- **Rich** - Enhanced terminal output and formatting.
- **TQDM** - Progress indicators for supported operations.
- **Matplotlib** - Data visualization and plotting.
- **Seaborn** - Statistical data visualization.
- **Pillow** - Image processing.

These libraries provide terminal presentation and visualization capabilities for components that integrate them.

## Security and Cryptography

- **Cryptography** - Cryptographic primitives and security-related utilities.
- **PyOpenSSL** - OpenSSL-based cryptographic and TLS functionality.

The availability of these libraries does not imply that every cryptographic or TLS-related capability is currently implemented.

## Development and Testing Dependencies

The following dependencies are declared under `[project.optional-dependencies].dev`.

### Testing

- **Pytest** - Automated testing framework.
- **Pytest-asyncio** - Support for testing asynchronous code.
- **Pytest-cov** - Test coverage reporting.
- **Pytest-xdist** - Parallel test execution.
- **Pytest-timeout** - Test execution timeout management.

### Static Analysis and Code Quality

- **Mypy** - Static type checking.
- **Ruff** - Linting, import sorting, and configured code quality checks.
- **Pylint** - Python code analysis and quality assessment.
- **Flake8** - Python style and lint checking.
- **Bandit** - Static security analysis for Python code.

### Formatting and Development Workflow

- **Black** - Python code formatting.
- **Pre-commit** - Git hooks for running configured checks before commits.
- **Loguru** - Logging utilities for development and supported tooling.

### Packaging

- **Build** - Building Python distribution packages.

## Dependency Management

Project dependencies are declared in `pyproject.toml`.

Runtime dependencies are listed under:

`[project].dependencies`

Development and testing dependencies are listed under:

`[project.optional-dependencies].dev`

The project uses setuptools as its build backend, with the build requirements declared under `[build-system]`.

### Python Version

AAPP-MART currently requires:

- Python 3.13 or later.

### Version Constraints

Dependencies use version constraints to define supported minimum versions.

PyTorch is explicitly pinned to version `2.15.0`, while the other dependencies use their declared minimum version requirements.

## Dependency and Feature Boundaries

AAPP-MART maintains a distinction between declared dependencies and implemented functionality.

In particular:

- The presence of machine learning libraries does not establish that trained machine learning models are available.
- Graph-processing dependencies do not imply that every graph-analysis capability has been implemented.
- HTTP libraries do not imply that real network scanning or external data retrieval is performed.
- Cryptographic dependencies do not imply that all security-related capabilities are implemented.
- Development dependencies are not automatically runtime capabilities.

Community Edition functionality must remain independent of Enterprise-specific packages and modules.

## Maintenance

Dependency documentation should be updated whenever dependencies are added, removed, or reclassified.

Implemented functionality should be documented separately from dependency availability to maintain technical accuracy and prevent unsupported capability claims.
