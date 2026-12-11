# Phase 1 Engineering Domain Specification

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Reference scenario:** Single-storey, three-bedroom residential building, Abuja, Nigeria (~103 m², ~4 occupants, ~4.55 kWh/day provisional). All reference values are editable and marked as assumptions; none are hardcoded engineering constants.

---

## Document Index

| Document | Purpose |
|----------|---------|
| `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md` | Authoritative overview (this document) |
| `DOMAIN_ENTITY_CATALOGUE.md` | Every entity, value object, service, and aggregate boundary |
| `DOMAIN_RELATIONSHIPS.md` | Entity relationships and Mermaid diagrams |
| `ENGINEERING_CALCULATION_BOUNDARIES.md` | Calculation module contracts, inputs, outputs, validation |
| `UNITS_AND_MEASUREMENT_STANDARD.md` | Pint-based unit strategy, canonical SI units, battery capacity |
| `DATA_PROVENANCE_AND_VERSIONING.md` | Source attribution, verification, snapshots, staleness |
| `DOMAIN_DATA_FLOW.md` | End-to-end data flow, project creation to report |
| `PHASE_1_OPEN_DECISIONS.md` | Approved, under-evaluation, and deferred decisions |

---

## 1. Executive Summary

The platform allows users to create building floor plans, place electrical assets, model electrical installations, configure solar PV with battery storage and grid interaction, simulate energy flows, compare scenarios, and generate engineering reports.

The architecture is a **modular monolith** with three concerns that must never be conflated:

1. **Spatial / physical domain** — building geometry, rooms, physical placement of equipment.
2. **Electrical installation domain** — distribution boards, circuits, protective devices, conductors, electrical points.
3. **Energy system domain** — PV arrays, inverters, batteries, grid connections, and energy-flow topology.

A `Project` is the workspace, ownership, and lifecycle boundary — **not** the aggregate root of the entire engineering graph. Independent aggregates exist for Building, ElectricalInstallation, EnergySystem, SimulationScenario, and SimulationRun. Cross-aggregate references preserve identity and revision information.

The **Calculation Engine** is a pure-Python domain module (NumPy/SciPy, Pint for units) that operates independently of FastAPI and the frontend. FastAPI and the frontend are thin adapters over it.

Jobs are synchronous initially; Celery/Redis are introduced only when justified by simulation latency.

No application code, database migrations, SQLAlchemy models, API endpoints, or frontend components are created in this phase. This document is specification only.

---

## 2. Domain Module Boundaries

| Module | Owns | Responsibility | Depends On |
|--------|------|----------------|------------|
| `building` | Building, Floor, Room, Wall, Door, Window, RoofSurface | Spatial geometry, adjacency, area, orientation | — |
| `spatial` | SpatialPlacement | Physical location of an equipment instance within a room | building |
| `electrical` | ElectricalInstallation, DistributionBoard, Circuit, ProtectiveDevice, Conductor, ElectricalPoint | Electrical connectivity, ratings, protection devices | building |
| `asset` | EquipmentDefinition, EquipmentInstance, ElectricalConnection | Equipment specifications, physical instances, circuit connection | electrical |
| `energy` | EnergySystem, EnergyComponent, Port, Connection | Energy-system topology, ports, connections | electrical (boundary interface only) |
| `weather` | WeatherDataset | External irradiance/temperature data source reference | — |
| `load` | LoadProfile, connected load, demand | Connected-load calculation, demand estimation, time-series profiles | asset, building |
| `solar` | PV generation calculation | Plane-of-array irradiance, module temperature, DC generation, inverter AC output | weather, energy |
| `storage` | Battery charge/discharge, state of charge | Battery energy balance, SOC trajectory | energy |
| `grid` | Grid import/export, energy balance, unmet demand | Net grid exchange, system losses, curtailment | solar, storage, load |
| `simulation` | SimulationScenario, SimulationRun, SimulationResult | Scenario configuration, immutable run snapshots, simulation execution | load, solar, storage, grid, weather |
| `reporting` | EngineeringReport | Assemble inputs, assumptions, provenance, results | all result modules |

**Cross-domain rule:** Physical placement (`SpatialPlacement`) and electrical connectivity (`ElectricalConnection`) are separate associations on an `EquipmentInstance`. Neither implies the other.

---

## 3. Aggregate Boundaries

| Aggregate Root | Internal Entities | Consistency Boundary |
|----------------|-------------------|----------------------|
| `Project` | metadata, ownership, revision, active-scenario reference | Workspace scope; references other aggregates by `(id, version, revision)` only |
| `Building` | Floor, Room, Wall, Door, Window, RoofSurface | Spatial graph loaded as a unit |
| `ElectricalInstallation` | DistributionBoard, Circuit, ProtectiveDevice, Conductor, ElectricalPoint | Connectivity graph loaded as a unit |
| `EnergySystem` | EnergyComponent, Port, Connection | Topology graph loaded as a unit |
| `SimulationScenario` | input version references | References Building, ElectricalInstallation, EnergySystem, WeatherDataset, calculation-method versions |
| `SimulationRun` | immutable input snapshot | Owns the frozen copy of all inputs for one execution |

**Cross-aggregate consistency:** maintained by application services via optimistic concurrency (revision numbers). No aggregate loads another aggregate's internal graph. An entire project is never loaded as one aggregate.

---

## 4. Core Domain Concepts

### Three never-conflated relationships for an appliance/equipment instance:

1. **Physical placement** — `EquipmentInstance` → `SpatialPlacement` → `Room` (where it sits).
2. **Electrical connectivity** — `EquipmentInstance` → `ElectricalConnection` → `Circuit` or `ElectricalPoint` (how it is wired).
3. **Energy-system role** — `EquipmentInstance` → `EnergyComponent` → `Port` → `Connection` (how it participates in generation/storage/grid energy flows).

These three relationships are independent. An instance may have a placement without an electrical connection (spare equipment), an electrical connection without an energy component (a lamp on a circuit), or an energy component without a placement (not applicable in MVP; components map 1:1 to instances).

### Equipment vs EnergyComponent identity

- `EquipmentDefinition` — reusable specification (manufacturer, model, rated values, datasheet reference). Project-scoped in MVP.
- `EquipmentInstance` — physical item (serial, commissioning date, operating condition). References one definition.
- `EnergyComponent` — that item's role in the energy-system topology (type, ports, ratings relevant to energy flow). 1:1 with `EquipmentInstance` in MVP. A hybrid inverter is one component with multiple ports; separate physical devices receive separate instances and components.

---

## 5. Architectural Principles

- **Separation of concerns:** spatial placement, electrical connectivity, and energy-system topology are distinct domains.
- **No microservices:** modular monolith; split only on demonstrated need.
- **No 3D/business-logic mixing:** Three.js / React Three Fiber visual objects are presentation-layer only and never participate in engineering business logic.
- **No hardcoded regulatory assumptions:** all reference values are editable and provenance-tagged.
- **No compliance claims:** the platform does not claim installation safety, certification, or regulatory compliance.
- **Calculation-engine independence:** pure Python, testable without FastAPI or the frontend.
- **Reproducibility:** every `SimulationRun` owns an immutable input snapshot including weather dataset version and calculation-method version.

---

## 6. Engineering Assurance Output Categories

Every simulation/report output carries one of three categories. The application never automatically assigns professional approval.

| Category | Meaning | Permitted Use |
|----------|---------|---------------|
| Educational estimate | Illustrative, for learning | Teaching, exploration only |
| Preliminary engineering assessment | Early-stage sizing and option comparison | Requires engineering review before design use |
| Professionally reviewed output | Reviewed by a qualified engineer | May inform installation decisions |

No simulation result or compatibility check implies installation safety, certification, or regulatory compliance. A disclaimer to this effect appears on all outputs.

---

## 7. MVP Boundaries

- Single-storey residential building (reference: Abuja, Nigeria).
- Single-phase electrical installation (architecture preserves a path to three-phase).
- Circuit-level lighting load groups (individual fixture instances possible later).
- Hourly simulation timestep (configurable sub-hourly support in engine architecture).
- JSON reports first; PDF later.
- Project-scoped equipment definitions (shared catalogue later).
- PVGIS first weather-source candidate; NASA POWER under evaluation.
- Synchronous job execution (Celery/Redis later if justified).
- No electrical network solver, no fault analysis, no protection coordination.

---

## 8. Links to Supporting Documents

- Entity details: `DOMAIN_ENTITY_CATALOGUE.md`
- Relationships and diagrams: `DOMAIN_RELATIONSHIPS.md`
- Calculation contracts: `ENGINEERING_CALCULATION_BOUNDARIES.md`
- Units: `UNITS_AND_MEASUREMENT_STANDARD.md`
- Provenance and versioning: `DATA_PROVENANCE_AND_VERSIONING.md`
- Data flow: `DOMAIN_DATA_FLOW.md`
- Open decisions: `PHASE_1_OPEN_DECISIONS.md`

---

**End of specification.** This document is implementation-ready but contains no application code.