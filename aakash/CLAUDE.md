# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Python Backend Commands
- **Install dependencies**: `uv sync`
- **Run Aakash service**: `aakash run all` (starts both backend and UI)
- **Run backend only**: `aakash run server`
- **Run UI only**: `aakash run ui`
- **Check status**: `aakash status`
- **Stop services**: `aakash stop all`
- **Quickstart**: `aakash quickstart` (for first-time setup with DB migrations)

### Code Quality & Testing
- **Lint**: `ruff check` and `ruff format`
- **Type checking**: `mypy aakash`
- **Run tests**: `pytest tests/`
- **Pre-commit hooks**: `pre-commit run --all-files`

### Frontend Commands (in aakash-frontend/)
- **Install dependencies**: `npm install`
- **Development**: `npm run dev`
- **Build**: `npm run build`
- **Lint**: `npm run lint`
- **Format**: `npm run format`

### Database Management
- **Run migrations**: `alembic upgrade head`
- **Create migration**: `alembic revision --autogenerate -m "description"`

## Architecture Overview

Aakash is a browser automation platform that uses LLMs and computer vision to interact with websites. The architecture consists of:

### Core Components
- **Agent System** (`aakash/forge/agent.py`): LLM-powered agent loop for web navigation and task execution
- **Public Library** (`aakash/library/`): User-facing `from aakash import Aakash` interface and SDK-style page/browser/locator wrappers
- **Browser Engine** (`aakash/webeye/`): Playwright-based browser automation with computer vision
- **Workflow Engine** (`aakash/services/`): Orchestrates complex multi-step workflows
- **API Layer** (`aakash/forge/`): FastAPI-based REST API and WebSocket support

### Key Directories
- `aakash/forge/agent.py` + `aakash/forge/agent_functions.py`: LLM-powered agent loop for web interaction
- `aakash/library/`: Public `Aakash` class and library-facing SDK wrappers
- `aakash/webeye/`: Browser automation, DOM scraping, action execution
- `aakash/forge/`: FastAPI server, API endpoints, request handling
- `aakash/forge/sdk/`: Internal SDK — DB, routes, schemas, workflow, copilot, executor, cache
- `aakash/services/`: Business logic for tasks, workflows, and browser sessions
- `aakash/cli/`: Command-line interface
- `aakash/client/`: Generated Python client SDK
- `aakash-frontend/`: React-based UI for task management and monitoring
- `alembic/`: Database migrations

### Workflow System
- **Blocks**: Modular components (navigation, extraction, validation, loops, etc.)
- **Parameters**: Dynamic values passed between blocks
- **Runs**: Execution instances of workflows
- **Browser Sessions**: Persistent browser state across workflow steps

### Data Flow
1. User creates tasks/workflows via UI or API
2. Agent system plans actions using LLM analysis of screenshots
3. Browser engine executes actions via Playwright
4. Results are captured, processed, and stored
5. Workflow orchestrator manages multi-step sequences

## Development Notes

### Environment Setup
- Requires Python 3.11+ and Node.js
- Uses UV for Python dependency management
- PostgreSQL database (managed via Docker or local install)
- Browser dependencies installed via Playwright

### LLM Configuration
Configure via environment variables or the interactive `aakash init` wizard:
- Supports OpenAI, Anthropic, Azure OpenAI, AWS Bedrock, Gemini, Ollama
- Uses `LLM_KEY` to specify which model to use
- `SECONDARY_LLM_KEY` for lightweight agent operations

### Testing Strategy
- Unit tests in `tests/unit/`
- Integration tests require browser automation setup
- Use `pytest` with async support for testing

### Code Style
- Python: Ruff for linting and formatting (configured in pyproject.toml)
- TypeScript: ESLint + Prettier (configured in aakash-frontend/)
- Line length: 120 characters
- Use type hints and async/await patterns