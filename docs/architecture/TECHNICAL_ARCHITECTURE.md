# CircuitPlan Technical Architecture

**Project:** CircuitPlan — Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 2 — Technical Foundation  
**Status:** Draft  
**Source of truth:** `docs/engineering/` (Phase 1 approved engineering domain specification)

---

## 1. System Architecture

CircuitPlan follows a **modular monolith** architecture with a strict separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                      Presentation Layer                      │
│  Next.js 16 (App Router)  │  React 19  │  Tailwind CSS 4   │
└─────────────────────────────────────────────────────────────┘
                              │ HTTP/JSON
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│  /health  │  /ready  │  (future domain endpoints)          │
└─────────────────────────────────────────────────────────────┘
                              │ SQLAlchemy 2 / psycopg
┌─────────────────────────────────────────────────────────────┐
│                     Persistence (PostgreSQL 16)              │
│  Alembic-managed schema  │  Baseline revision 0001          │
└─────────────────────────────────────────────────────────────┘
                              │ (future, Phase 3+)
┌─────────────────────────────────────────────────────────────┐
│              Pure-Python Calculation Engine (domain)         │
│  NumPy/SciPy  │  Pint (units)  │  Independent of API/FE    │
└─────────────────────────────────────────────────────────────┘
```

**Three never-conflated concerns** (per Phase 1 spec):
1. **Spatial / physical domain** — building geometry, rooms, equipment placement.
2. **Electrical installation domain** — distribution boards, circuits, protective devices, conductors.
3. **Energy system domain** — PV arrays, inverters, batteries, grid connections, energy-flow topology.

A `Project` is the workspace and lifecycle boundary — not the aggregate root of the entire engineering graph. Independent aggregates exist for Building, ElectricalInstallation, EnergySystem, SimulationScenario, and SimulationRun.

---

## 2. Frontend / Backend Responsibilities

### Frontend (`apps/web/`)
- Next.js 16 App Router, React 19, Tailwind CSS 4, TypeScript strict mode.
- Presentation-only: renders UI, captures user input, displays results.
- **Never** contains engineering business logic, calculation logic, or Three.js scene logic.
- Three.js / React Three Fiber visual objects are presentation-layer only and never participate in engineering business logic (Phase 1 principle).
- Communicates with backend via HTTP/JSON at an environment-configured API URL.
- No secrets stored in frontend code or committed environment files.

### Backend (`services/api/`)
- FastAPI 0.168+, Python 3.14, SQLAlchemy 2.1, Alembic for migrations.
- Thin adapter over the future calculation engine.
- Provides `/health` (process health, no dependencies) and `/ready` (dependency readiness including PostgreSQL).
- Future domain endpoints will be added under `/api/` as Phase 3+ entities are implemented.
- No engineering domain entities, calculations, PV models, battery simulation, floor-plan editing, Three.js, authentication, or regulatory compliance in Phase 2 (per CONTRIBUTING.md strict exclusions).

---

## 3. API Boundaries

| Endpoint | Method | Phase | Description | Dependencies |
|----------|--------|-------|-------------|--------------|
| `/health` | GET | 2 | API process health | None |
| `/ready` | GET | 2 | Dependency readiness (PostgreSQL) | PostgreSQL |
| `/api/*` | — | 3+ | Future domain endpoints | TBD |

**API design principles:**
- JSON request/response bodies.
- Pydantic models for request validation and response serialization.
- Pydantic-settings for configuration via environment variables.
- Structured error responses via `http_error()` helper (code + details array).
- No authentication in Phase 2 (deferred per Phase 1 open decision A4 / deferred D2).

**Versioning:** API version is exposed via `settings.APP_VERSION` (currently `0.1.0`). No URL versioning in Phase 2.

---

## 4. Database Responsibilities

- **Engine:** PostgreSQL 16 (via Docker Compose for local development).
- **Driver:** psycopg (binary) with SQLAlchemy 2.1 async/sync session management.
- **Migrations:** Alembic, baseline revision `0001_baseline` (no tables in Phase 2).
- **Schema ownership:** The database stores aggregate data (Project, Building, ElectricalInstallation, EnergySystem, SimulationScenario, SimulationRun, etc.) — none of which exist as tables in Phase 2.
- **Connection management:** SQLAlchemy engine with `pool_pre_ping=True`; session dependency via `get_db()`.
- **Readiness check:** `SELECT 1` against PostgreSQL at `/ready` endpoint.
- **No domain model tables** are created in Phase 2. The Alembic baseline establishes the version table so future domain model migrations can build on this foundation.

---

## 5. Domain and Calculation Engine Boundaries

**Calculation Engine** (future, Phase 3+):
- Pure-Python domain module (NumPy/SciPy, Pint for units).
- **Independent of FastAPI and the frontend** — testable without either.
- Operates on canonical SI units internally (Pint-based `Quantity` value object).
- No formulas invented or claimed as validated without evidence.
- Mathematical consistency checks (Tier 1) verified by unit tests.
- Independent engineering reference validation (Tier 2) required before a calculation is labelled validated.

**Modules (future):**
| Module | Responsibility | Depends On |
|--------|---------------|------------|
| building | Spatial geometry, adjacency, area, orientation | — |
| electrical | Electrical connectivity, ratings, protection | building |
| energy | Energy-system topology, ports, connections | electrical (boundary interface only) |
| load | Connected load, demand, time-series profiles | asset, building |
| solar | PV generation, inverter output | weather, energy |
| storage | Battery charge/discharge, SOC | energy |
| grid | Grid import/export, energy balance | solar, storage, load |
| simulation | Scenario config, run snapshots, execution | load, solar, storage, grid, weather |
| reporting | Engineering report assembly | all result modules |

**Boundary rule:** The calculation engine never imports FastAPI, SQLAlchemy, or frontend code. FastAPI and the frontend are thin adapters over it.

---

## 6. Simulation Architecture Direction (Future)

- **MVP:** Synchronous job execution (Celery/Redis deferred — deferred D6).
- **Timestep:** Hourly (configurable sub-hourly support in engine architecture — approved A5).
- **Reproducibility:** Each `SimulationRun` owns an immutable `SimulationInputSnapshot` (all versioned inputs, weather dataset version, calculation-method version).
- **Staleness:** Results from superseded inputs are flagged `stale` and excluded from reports by default.
- **No network solver, no fault analysis, no protection coordination** (Phase 1 known limitations).
- **Assurance categories:** Educational estimate / Preliminary engineering assessment / Professionally reviewed output. No automatic professional approval.

---

## 7. Data Flow

```
User → Next.js Frontend → HTTP/JSON → FastAPI Backend → SQLAlchemy → PostgreSQL
                                                      │
                                                      ▼
                                              (Future) Calculation Engine
```

Per Phase 1 `DOMAIN_DATA_FLOW.md`:
1. Project creation → Project + Site
2. Weather dataset selection → WeatherDataset reference
3. Building modelling → Building aggregate
4. Electrical installation modelling → ElectricalInstallation aggregate
5. Equipment placement → EquipmentInstance + SpatialPlacement + ElectricalConnection
6. Load assessment → LoadProfile, connected load, demand
7. Solar system configuration → EnergySystem aggregate
8. Compatibility validation → port compatibility warnings
9. Simulation → SimulationRun + immutable snapshot + result
10. Scenario comparison → result diff
11. Engineering report → JSON report + assurance category + disclaimer

**Three streams converge only at `EquipmentInstance`:** physical placement, electrical connectivity, and energy-system connectivity are independent associations.

---

## 8. Technology Decisions

| Layer | Technology | Version | Rationale |
|-------|-----------|---------|-----------|
| Backend framework | FastAPI | 0.168.0 | Async-capable, Pydantic validation, automatic OpenAPI |
| Backend language | Python | 3.14 | Type hints, performance, ecosystem |
| ORM / Migrations | SQLAlchemy + Alembic | 2.1.10 / 1.20.1 | Mature, async support, versioned schema |
| Database | PostgreSQL | 16 | ACID, JSONB, rich type system |
| Driver | psycopg (binary) | 3.3.10 | PostgreSQL-native, Python 3.14 compatible |
| Settings | pydantic-settings | 2.16.4 | Env var management, .env support |
| Frontend framework | Next.js | 16.5.1 | App Router, React Server Components |
| Frontend language | React / TypeScript | 19.3.1 / 5.x | Strict typing, component model |
| Styling | Tailwind CSS | 4.3.3 | Utility-first, design system friendly |
| Linting (backend) | Ruff | 0.8.0 | Fast, replaces flake8/isort/pydocstyle |
| Type checking (backend) | mypy | 1.13.0 | Strict gradual typing |
| Testing (backend) | pytest | 8.3.0 | Fixture-based, mature ecosystem |
| Linting (frontend) | ESLint | 10.x | Next.js-compatible, extensible |
| Package manager (backend) | uv | — | Fast, reliable Python package resolution |
| Package manager (frontend) | npm | — | Standard Node.js ecosystem |
| Container | Docker Compose | — | PostgreSQL 16 for local development |

---

## 9. Future Extension Points (Phase 3+)

| Area | Extension | Phase 2 Status |
|------|-----------|----------------|
| Domain entities | Project, Building, ElectricalInstallation, EnergySystem, etc. | Not implemented (Alembic baseline only) |
| Calculation engine | Pure-Python domain module with NumPy/SciPy + Pint | Not implemented |
| API endpoints | Domain CRUD endpoints under `/api/` | Only `/health` and `/ready` |
| Authentication | Multi-user ownership/access | Deferred (D2) |
| Background jobs | Celery / Redis for simulation latency | Deferred (D6) |
| Report format | PDF generation | Deferred (D1) |
| Three-phase support | Three-phase electrical installation | Deferred (D5) |
| Shared equipment catalogue | Global equipment definitions | Deferred (D4) |
| Per-fixture lighting | Individual fixture EquipmentInstances | Deferred (D7) |
| Weather source | PVGIS vs NASA POWER evaluation | Under evaluation (U1) |
| Solar calculation | PVLib vs custom model evaluation | Under evaluation (U2) |
| Three.js visualisation | Floor-plan / energy-system 3D view | Excluded from Phase 2 |

---

## 10. Phase 2 Acceptance Criteria

| Criterion | Status |
|-----------|--------|
| Backend: FastAPI with `/health` and `/ready` endpoints | ✅ Implemented |
| Backend: SQLAlchemy 2.1 + Alembic baseline migration | ✅ Implemented |
| Backend: Tests for `/health` and `/ready` | ✅ Implemented |
| Backend: ruff, mypy, pytest all passing | ✅ Verified (last commit) |
| Frontend: Next.js scaffold with App Router | ✅ Implemented |
| Frontend: Source files tracked in git (excluding node_modules, .next) | ✅ Staged |
| Infrastructure: Docker Compose with PostgreSQL 16 | ✅ Created (unverified — Docker unavailable) |
| Documentation: Technical architecture document | ✅ Created (this document) |
| Connectivity: Frontend page calls backend `/health` | ✅ Implemented |
| CI: Backend workflow (pytest, ruff, mypy) | ✅ Created |
| CI: Frontend workflow (ESLint, TypeScript, build) | ✅ Created |

---

**End of technical architecture.** This document describes the Phase 2 foundation and future extension direction. It does not modify any Phase 1 engineering specification documents.
