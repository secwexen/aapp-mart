# Getting Started

This guide will help you quickly set up and start using the AAPP-MART for authorized security assessment and analysis.

## 1. Clone the Repository

Clone the repository and move into the project directory:

```bash
git clone https://github.com/secwexen/aapp-mart.git
cd aapp-mart
```

## 2. Review the Repository Structure

The main project components are organized as follows:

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

## 3. Install Python

The project requires Python 3.13 or later.

Check the installed version:

```bash
python --version
```

or:

```bash
python3 --version
```

Install Python 3.13+ if the required version is not available.

## 4. Install Dependencies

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

## 5. Run the API

Start the local API server:

```bash
uvicorn aapp_mart.api.app:app --app-dir src --host 127.0.0.1 --port 8000
```

The API will be available at:

- **Health Check:** `http://127.0.0.1:8000/health`
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`
- **OpenAPI Schema:** `http://127.0.0.1:8000/openapi.json`

The API binds to `127.0.0.1` by default and is accessible only from the local machine.

## 6. Run the Test Suite

Run the automated tests before making changes:

```bash
pytest -m pytest -v
```

Alternatively, use the Makefile target:

```bash
make test
```

The test command uses the project's configured pytest options, including coverage reporting.
