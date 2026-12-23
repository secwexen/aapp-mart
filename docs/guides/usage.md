# Usage Guide

This guide explains the intended usage workflow for AAPP-MART, including input preparation, attack-path analysis, simulation, and result handling.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/secwexen/aapp-mart.git
cd aapp-mart
```

### 2. Set Up Python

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

### 3. Run the Test

```python
pytest -m pytest -v
```

Alternatively:

```bash
make test
```

The test command uses the project's configured pytest options, including coverage reporting.
