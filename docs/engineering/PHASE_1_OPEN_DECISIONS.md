# Phase 1 Open Decisions

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md`, all domain documents

---

## Decision Status Categories

| Category | Meaning |
|----------|---------|
| Approved | Decided; incorporated into the architecture and documents. |
| Under evaluation | Actively being investigated; no final decision yet. |
| Deferred | Deliberately postponed to a later phase; not in scope for Phase 1. |

---

## 1. Approved Decisions (incorporated into documents)

The following were previously open and are now approved. They are **not** open for further discussion unless new evidence arises.

| # | Decision | Where Documented |
|---|----------|------------------|
| A1 | Lighting: circuit-level load groups for MVP (individual fixture instances possible later) | DOMAIN_ENTITY_CATALOGUE.md |
| A2 | Battery: Wh is canonical energy capacity; nominal voltage and Ah remain separate attributes; Wh not derived from Ah without explicit voltage basis | UNITS_AND_MEASUREMENT_STANDARD.md, DOMAIN_ENTITY_CATALOGUE.md |
| A3 | Reporting: JSON first; PDF deferred to later phase | DOMAIN_DATA_FLOW.md, PHASE_1_OPEN_DECISIONS.md (deferred section) |
| A4 | Authentication: design multi-user ownership/access boundaries; implementation deferred to later foundation phase | PHASE_1_OPEN_DECISIONS.md (deferred section) |
| A5 | Simulation timestep: hourly MVP, with configurable sub-hourly support in engine architecture | ENGINEERING_CALCULATION_BOUNDARIES.md |
| A6 | Equipment definitions: project-scoped custom definitions for MVP; shared global catalogue later | DOMAIN_ENTITY_CATALOGUE.md |
| A7 | Units: adopt Pint for dimensional validation and conversion | UNITS_AND_MEASUREMENT_STANDARD.md |
| A8 | ElectricalConnection: MVP uses exactly one connection target — circuit_id XOR electrical_point_id, never both; point's parent circuit derived via point relationship; one active connection per EquipmentInstance | DOMAIN_ENTITY_CATALOGUE.md, DOMAIN_RELATIONSHIPS.md |
| A9 | EnergyComponent ↔ EquipmentInstance: 1:1 in MVP; one component exposes multiple ports; hybrid inverter is one component; separate physical devices = separate instances and components | DOMAIN_ENTITY_CATALOGUE.md, DOMAIN_RELATIONSHIPS.md |
| A10 | AC bus: point-to-point connections for simple connections; explicit bus components only when branching/shared connections needed; distribution board not duplicated as energy component | DOMAIN_RELATIONSHIPS.md |
| A11 | Solar calculation scope: hourly MVP model covering plane-of-array irradiance, module temperature estimation, DC generation, array losses, inverter efficiency and AC output/clipping; evaluate PVLib against requirements, not mandatory | ENGINEERING_CALCULATION_BOUNDARIES.md |
| A12 | Energy balance: bus balance separate from battery stored-energy calculation; charge/discharge measured at battery terminals; no double-counting; load served vs unmet demand separate; consistent sign conventions | ENGINEERING_CALCULATION_BOUNDARIES.md |
| A13 | Provenance: `verified` removed from source_type; verification_status is independent field | DATA_PROVENANCE_AND_VERSIONING.md, DOMAIN_ENTITY_CATALOGUE.md |

---

## 2. Under Evaluation (active investigation required)

| # | Decision | Implication | Recommended Next Action | Evidence Required |
|---|----------|-------------|------------------------|-------------------|
| U1 | Weather data source: PVGIS vs NASA POWER | Irradiance accuracy/coverage for Abuja, terms, cost, reproducibility affect PV generation validity | Compare PVGIS and NASA POWER using: geographic coverage, required variables, temporal resolution, historical coverage, data quality, API reliability, licensing, reproducibility. Record evidence and limitations. Do not claim validation based solely on agreement between sources. | Documented comparison matrix; recommendation |
| U2 | Solar calculation method: PVLib vs custom | Model validity depends on library; PVLib not mandatory prematurely | Specify the required hourly MVP model (plane-of-array irradiance, module temperature, DC generation, array losses, inverter efficiency, AC output/clipping). Evaluate PVLib against these requirements. | Model specification; PVLib fit assessment |

---

## 3. Deferred (postponed to later phase)

| # | Decision | Reason for Deferral | Recommended Next Action |
|---|----------|---------------------|------------------------|
| D1 | Report format: PDF generation | JSON sufficient for Phase 1; PDF is a formatting concern | Implement PDF generation after JSON reports are working |
| D2 | Authentication implementation | Multi-user boundaries designed in Phase 1; auth mechanics deferred | Implement authentication/authorization in a later foundation phase |
| D3 | Regulatory references: document sources, jurisdictions, versions | No compliance claims in Phase 1; standards research is out of scope | Document applicable Nigerian grid code / standards references with versions; do not implement compliance logic |
| D4 | Shared global equipment catalogue | Project-scoped definitions are sufficient for MVP | Evaluate shared catalogue after multiple projects exist |
| D5 | Three-phase electrical installation | Single-phase MVP is sufficient for reference scenario | Extend circuit/DB phase_system attribute when three-phase is required |
| D6 | Celery / Redis background jobs | Synchronous execution sufficient for initial simulation latency | Introduce only when simulation latency justifies it |
| D7 | Per-fixture lighting instances | Circuit-level load groups meet MVP needs | Add individual fixture EquipmentInstances when spatial lighting precision is required |

---

## 4. Cross-References to Approved Decisions

Approved decisions A1–A13 are reflected in:
- `DOMAIN_ENTITY_CATALOGUE.md` — equipment model, battery capacity, ElectricalConnection constraints, lighting distinction
- `UNITS_AND_MEASUREMENT_STANDARD.md` — Pint, canonical Wh battery capacity, Ah/V separate
- `DOMAIN_RELATIONSHIPS.md` — ElectricalConnection XOR, EnergyComponent 1:1, AC bus/boundary
- `ENGINEERING_CALCULATION_BOUNDARIES.md` — hourly timestep, solar scope, energy-balance separation
- `DATA_PROVENANCE_AND_VERSIONING.md` — provenance fields, verification_status independent of source_type
- `DOMAIN_DATA_FLOW.md` — JSON first, hourly timestep, flow steps
- `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md` — MVP boundaries, assurance categories

---

**End of open decisions.** No application code included.