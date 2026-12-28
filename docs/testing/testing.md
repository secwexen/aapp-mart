# Testing

This document describes how to run tests for AAPP-MART and verify the behavior of its core components.

## Install Dependencies

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Linux or macOS:

```bash
source .venv/bin/activate
```

Activate it on Windows:

```bash
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install .
```

Install the development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Run Tests

Run the complete test suite:

```bash
python -m pytest -v
```

Alternatively:

```bash
make test
```
