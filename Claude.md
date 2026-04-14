# Project: Full-Stack FastAPI + Vite

## Tech Stack
- **Backend**: Python 3.11+, FastAPI, Pydantic v2
- **Package Manager**: uv (MANDATORY)
- **Frontend**: Vite, React, TypeScript, Tailwind CSS
- **Frontend Manager**: npm

## Core Commands
### Backend (uv)
- Install: `uv sync`
- Add Dependency: `uv add <package>`
- Dev Server: `uv run fastapi dev backend/main.py`
- Lint/Format: `uv run invoke quality`

### Frontend (Vite)
- Install: `npm install`
- Dev Server: `npm run dev`
- Build: `npm run build`
- Type Check: `npm run type-check`

## Project Structure
- `/backend` - FastAPI application code
- `/frontend` - Vite + React application code
- `pyproject.toml` - uv configuration
- `package.json` - Frontend configuration

## Rules & Conventions
### Backend (Python/FastAPI)
- **Always** use `uv run` to execute scripts or servers.
- **Typing**: Use strict type hints with Pydantic v2 models.
- **Async**: Prefer `async def` for route handlers.
- **Dependencies**: Use FastAPI's `Depends()` for DI.
- **Style**: Follow Ruff defaults. Use `uv run ruff format` before committing.

### Frontend (TS/Vite)
- **TypeScript**: No `any`. Use strict interfaces for API responses.
- **Imports**: Use absolute paths (e.g., `@/components/`) if configured in vite.config.ts.
- **Components**: Functional components with named exports only.
- **State**: Prefer TanStack Query (React Query) for server state.

## Implementation Workflow
1. When adding a feature, start with the Backend Pydantic model.
2. Update the FastAPI router and verify with a test.
3. Export/Mirror types to the Frontend TypeScript definitions.
4. Implement the UI component using the new types.