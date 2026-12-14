# Development Setup

This guide explains how to prepare a local development environment for AAPP-MART Community Edition.

## Prerequisites

Ensure the following tools are installed before starting:

- Python 3.13 or later.
- Git.
- pip.
- A terminal (PowerShell, Command Prompt, or Bash).

Verify the Python and Git installations:

```bash
python --version
python -m pip --version
git --version
```

## Clone the Repository

Clone the AAPP-MART repository:

```bash
git clone https://github.com/secwexen/aapp-mart.git
```

Navigate to the project directory:

```bash
cd aapp-mart
```

## Create a Virtual Environment

Create an isolated Python virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Verify the active Python interpreter:

```bash
python --version
```

## Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install AAPP-MART in editable mode with development dependencies:

```bash
python -m pip install -e ".[dev]"
```

This installs the project and its declared development dependencies, including:

- pytest
- pytest-cov
- pytest-asyncio
- mypy
- black
- ruff
- pylint
- flake8
- bandit
- pre-commit

Editable installation allows source code changes to be used directly without reinstalling the package after every modification.

## Verify Installation

Verify that the package is installed:

```bash
python -m pip show aapp-mart
```

Check the CLI version:

```bash
aapp-mart --version
```

Validate the application configuration:

```bash
aapp-mart --check-config
```

## Run Tests

Run the complete test suite:

```bash
python -m pytest
```

The project's pytest configuration automatically enables:

- Branch coverage.
- Coverage reporting.
- HTML coverage reports.
- XML coverage reports.
- Parallel test execution.
- An 80% minimum coverage threshold.

The HTML coverage report is generated under:

```text
reports/coverage/
```

The XML coverage report is generated at:

```text
coverage.xml
```

## Run Code Quality Checks

Run the available code quality tools:

**Mypy**

```bash
python -m mypy --explicit-package-bases src tests
```

**Pylint**

```bash
python -m pylint src tests
```

**Flake8**

```bash
python -m flake8 src tests
```

**Ruff**

```bash
python -m ruff check src tests
```

**Black**

```bash
python -m black --check src tests
```

**Bandit**

```bash
python -m bandit -c pyproject.toml -r src
```

## Development Guidelines

- Use the virtual environment for all development activities.
- Follow the project's Python 3.13 compatibility requirement.
- Maintain type annotations and strict Mypy compatibility.
- Write automated tests for new functionality and bug fixes.
- Keep all development activities within the AAPP-MART Community Edition scope.
- Keep simulation agents offline and input-driven.
- Never commit `.env` files, credentials, or other secrets.
- Run relevant tests and quality checks before submitting changes.
