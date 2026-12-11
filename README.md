# CircuitPlan

Building Electrical and Solar Energy Modelling Platform — Technical Foundation (Phase 2).

## Repository Structure

```
circuitplan/
├── apps/web/                  # Next.js + TypeScript frontend
├── services/api/              # FastAPI backend
├── docs/engineering/          # Approved Phase 1 engineering specifications
├── docs/architecture/         # Technical architecture documentation
├── infra/docker/              # Docker Compose and infrastructure config
├── .github/workflows/         # CI workflows
└── packages/                  # Reserved for later (domain, calculations, simulation)
```

## Getting Started

### Prerequisites

- Python 3.13 or 3.14
- Node.js 22+
- Docker (optional, for PostgreSQL via Docker Compose)

### Backend

```bash
cd services/api
uv sync
uv run uvicorn src.main:app --reload
```

### Frontend

```bash
cd apps/web
npm install
npm run dev
```

### Database (Docker Compose)

```bash
cd infra/docker
docker compose up -d
```

## Testing

### Backend

```bash
cd services/api
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy src/
```

### Frontend

```bash
cd apps/web
npm run lint
npx tsc --noEmit
npm run build
```

## Phase 1 Engineering Documentation

See `docs/engineering/` for the approved engineering domain specification:
- `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md`
- `DOMAIN_ENTITY_CATALOGUE.md`
- `DOMAIN_RELATIONSHIPS.md`
- `ENGINEERING_CALCULATION_BOUNDARIES.md`
- `UNITS_AND_MEASUREMENT_STANDARD.md`
- `DATA_PROVENANCE_AND_VERSIONING.md`
- `DOMAIN_DATA_FLOW.md`
- `PHASE_1_OPEN_DECISIONS.md`

## License

Proprietary — internal use only.