# Contributing to CircuitPlan

## Development Workflow

1. Clone the repository.
2. Follow the setup instructions in `README.md`.
3. Create a feature branch from `main`.
4. Implement changes following the existing code style.
5. Run backend checks: `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src/`, `uv run pytest`.
6. Run frontend checks: `npm run lint`, `npx tsc --noEmit`, `npm run build`.
7. Commit with a conventional commit message (e.g., `feat:`, `fix:`, `chore:`).
8. Open a pull request.

## Code Style

- Backend: Ruff for linting and formatting, mypy for type checking.
- Frontend: ESLint, TypeScript strict mode, Tailwind CSS.

## Phase 1 Engineering Documentation

The eight documents in `docs/engineering/` are the approved engineering domain specification. Do not modify their technical content without review and approval.

## Strict Exclusions (Phase 2)

Do not implement engineering domain entities, calculations, PV models, battery simulation, floor-plan editing, Three.js, authentication, or regulatory compliance in this phase. These belong to later phases.