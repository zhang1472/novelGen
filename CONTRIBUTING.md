# Contributing to C2-MANS

We welcome contributions! This project aims to demonstrate a robust Neuro-Symbolic architecture for narrative generation. Please follow these guidelines to maintain code quality and stability.

## 🛠 Development Setup

We use `uv` for fast dependency management and `pre-commit` for code quality checks.

1.  **Install Development Dependencies**:
    ```bash
    uv pip install -e ".[dev]"
    ```

2.  **Install Pre-commit Hooks**:
    This ensures that linting and formatting are checked before every commit.
    ```bash
    pre-commit install
    ```

## 🧪 Testing

This project adheres to a strict **Test-Driven Development (TDD)** workflow.
*   **Unit Tests**: Located in `tests/core/` and `tests/agents/`.
*   **Integration Tests**: Located in `tests/integration/`.

**Running Tests**:
```bash
# Run all tests
uv run pytest

# Run only unit tests
uv run pytest tests/core tests/agents

# Run integration tests (Mocked)
uv run pytest tests/integration
```

**Note**: Integration tests are mocked by default to avoid consuming API credits during routine CI/CD.

## 🎨 Code Style & Linting

We use `ruff` for both linting and formatting. It replaces `black`, `isort`, and `flake8`.

*   **Check for errors**:
    ```bash
    uv run ruff check .
    ```
*   **Fix errors automatically**:
    ```bash
    uv run ruff check . --fix
    ```
*   **Format code**:
    ```bash
    uv run ruff format .
    ```

## 📝 Pull Request Workflow

1.  **Fork** the repository.
2.  **Create a branch** for your feature (`git checkout -b feature/amazing-feature`).
3.  **Write Tests**: Ensure your new feature is covered by a test case.
4.  **Implement**: Write the code to pass the test.
5.  **Verify**: Run `uv run pytest` and ensure all tests pass (Green).
6.  **Lint**: Run `uv run ruff check . --fix`.
7.  **Commit**: Push your changes and open a Pull Request.

## 🧠 Architectural Guidelines

*   **State Separation**: Never hardcode narrative state in the Agent's system prompt. All state must live in `src/core/state_models.py` and be injected via Tools.
*   **Tool Usage**: Agents should interact with the world *only* via the Tools defined in `src/agents/tools.py`.
*   **Neuro-Symbolic**: If an Agent needs to "remember" something for the next chapter, it *must* record it in the `ChekhovRegister` or `RelationshipGraph`.
