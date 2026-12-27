# Contributing to AAPP-MART 

Thank you for your interest in contributing to AAPP-MART.

We welcome improvements to:

- Code Contributions
- Documentation
- Testing
- Issues & Suggestions
- Feature Suggestions
- Security Contributions

## Before You Start

For planned features and project direction, see [ROADMAP](ROADMAP.md).

Before starting a substantial change, please open an issue describing:

- The proposed change
- The problem or use case
- Your implementation approach

This helps prevent duplicate work and keeps changes focused.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/secwexen/aapp-mart.git
cd aapp-mart
```

### 2. Create a branch

```bash
git checkout -b feature/feature-name
```

### 3. Review the Repository Structure

```text
data/                # Data files and data sources
deployment/          # Deployment and infrastructure configurations
docs/                # Project documentation
examples/            # Usage examples and templates
models/              # Model files or model definitions
observability/       # Logging, metrics, and tracing configurations
scripts/             # Helper and automation scripts
src/aapp_mart/       # Application source code
tests/               # Automated tests
```

### 4. Set Up Python

Use a supported Python version.

```python
python --version
python -m venv .venv
```

Activate it on Linux or macOS:

```bash
source .venv/bin/activate
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install .
python -m pip install -e ".[dev]"
```

### 5. Run the Test

```python
pytest -m pytest -v
```

Alternatively:

```bash
make test
```

The test command uses the project's configured pytest options, including coverage reporting.

## Guidelines

- Follow Python best practices (PEP 8).
- Write clear, readable, and well-documented code.
- Add or update tests for new functionality.
- All new features must align with the documented architecture.
- Avoid introducing breaking changes without discussion.
- Keep code compatible with the project Apache-2.0 license.

## Documentation

- Contributions to the documentation are gladly accepted.
- Update [README](README.md) or other documentation as needed
- Follow Markdown formatting and style conventions

## Pull Requests Process

All pull requests must:

- Be based on the latest `main` branch
- Pass all CI checks (unit tests, linting, formatting)
- Include a clear description of the changes
- Reference related issues or discussions when applicable
- Include necessary documentation updates if functionality, APIs, or CLI changes

## Quality Checks

Run the checks that apply to your changes:

```bash
python -m pytest -v
black --check .
flake8 .
isort --check-only .
```

## Code of Conduct

By contributing, you agree to follow the project’s [Code of Conduct](CODE_OF_CONDUCT.md).    
Respectful and professional communication is expected at all times.

## License

By contributing to AAPP-MART, you acknowledge and agree that all contributions submitted to the project will be licensed under the terms of the Apache-2.0 License.

Copyright © 2026 secwexen.

For full license details, see [LICENSE](LICENSE).

## Thank You

Thank you for helping improve AAPP-MART.
