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

For planned features and project direction, see [ROADMAP.md](ROADMAP.md).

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
docs/                # Project documentation
src/aapp_mart/       # Application source code
tests/               # Automated tests
Makefile             # Development and build commands
pyproject.toml       # Project and tool configuration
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

### 5. Run the Test Suite

```python
pytest -m pytest -v
```

Alternatively:

```bash
make test
```

The test command uses the project's configured pytest options, including coverage reporting.

## Development Guidelines

- Follow Python best practices (PEP 8).
- Write clear, readable, and well-documented code.
- Add or update tests for new functionality.
- Use the provided test framework (pytest) and ensure all tests pass:
```python
python -m pytest -v
```
- All new features must align with the documented architecture.
- Avoid introducing breaking changes without discussion.
- Keep code compatible with the project Apache-2.0 license.
  
## Branching and Merge Policy

- Use descriptive branch names: `feature/*`, `fix/*`, `docs/*`, `chore/*`, `refactor/*`, `test/*`
- Base your branch on the latest `main`
- Before merging, rebase or squash commits to maintain a clean history
- Merges should be performed via Pull Request after review

## Pull Requests

All pull requests must:

- Be based on the latest `main` branch
- Pass all CI checks (unit tests, linting, formatting)
- Include a clear description of the changes
- Reference related issues or discussions when applicable
- Include necessary documentation updates if functionality, APIs, or CLI changes

### Code Review Process

- At least one reviewer must approve the PR
- Reviewers check for code quality, tests, security, and documentation updates
- Feedback must be addressed before merging

## Documentation Contributions

- Contributions to the documentation are gladly accepted.
- Update [README](README.md) or other documentation as needed
- Follow Markdown formatting and style conventions

## Code of Conduct

By participating in this project, you agree to act respectfully and professionally.
Harassment, abuse, or malicious contributions will not be tolerated.

## License

By contributing to AAPP-MART, you acknowledge and agree that all contributions submitted to the project will be licensed under the terms of the Apache-2.0 License.

For full license details, see [LICENSE](LICENSE).

## Thank You

Thank you for helping improve AAPP-MART.
