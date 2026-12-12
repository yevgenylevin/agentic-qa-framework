# Agentic QA Framework

A practical QA automation and agentic AI engineering project combining traditional software testing with specialized AI agents.

## Project objectives

- UI automation using Python, Pytest and Playwright.
- REST API testing and database validation.
- Specialized AI agents for test planning, execution and failure analysis.
- Automated defect reporting.
- Docker-based testing environments.
- CI/CD integration using GitHub Actions.

## Technology stack

- Python 3.12
- Pytest
- Playwright
- VS Code
- Git and GitHub

## Running tests

```powershell
python -m pytest -v
```


## API documentation and contract testing

The project includes an OpenAPI 3.1 specification,
automated contract validation and optional interactive
Swagger UI tooling.

- [OpenAPI specification](exercises/api_testing/openapi.yaml)
- [Swagger UI installation and usage](tools/swagger/README.md)

Swagger UI dependencies are isolated from the core
Python framework. The automated OpenAPI and launcher
regression tests do not require npm dependencies.


## Project status

Under active development.
