# Data Provenance and Versioning

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `DOMAIN_ENTITY_CATALOGUE.md`, `UNITS_AND_MEASUREMENT_STANDARD.md`, `ENGINEERING_CALCULATION_BOUNDARIES.md`, `DOMAIN_RELATIONSHIPS.md`

---

## 1. Provenance Model

Every significant engineering input carries a `Provenance` value object:

| Field | Type | Allowed Values / Notes |
|-------|------|------------------------|
| `source_type` | Enum | measured, manufacturer_spec, user_specified, assumption, estimate |
| `source_ref` | String | Datasheet, invoice, measurement log, user note, assumption registry id |
| `recorded_at` | DateTime | Timestamp when the value was recorded |
| `unit` | String | Unit of the value (see Units standard) |
| `verification_status` | Enum | unverified, reviewer_approved, site_verified |
| `assumption_flag` | Boolean | true for provisional/reference-scenario values |

### Key distinctions

- **`source_type`** describes *where the value came from*. `verified` is **not** a source type.
- **`verification_status`** describes *independent verification* of the value. It is orthogonal to `source_type`. A `manufacturer_spec` value may be `unverified` or `site_verified`; a `user_specified` value may be `reviewer_approved`.
- **`assumption_flag`** marks provisional values. Reference-scenario values (103 m², Abuja, 4 occupants, 4.55 kWh/day) default to `source_type: assumption` + `assumption_flag: true`. They remain editable and are never hardcoded engineering constants.

### Outputs

Simulation outputs are marked `source_type: estimate` unless verified against measurement. Outputs never inherit `assumption_flag` from inputs directly; they carry their own provenance.

---

## 2. Versioning and Invalidation

### Aggregate revisions

Each aggregate (Project, Building, ElectricalInstallation, EnergySystem, SimulationScenario) carries a `revision` integer. Any change to the aggregate bumps its revision. Cross-aggregate references preserve `(id, version, revision)`.

### Weather dataset versions

Weather datasets are immutable files/records. A change to weather data creates a new `WeatherDataset` version (new id or version field). Simulation runs reference the dataset version id. Previous versions are never modified.

### Calculation method / engine versions

The calculation engine version is stored on every `SimulationRun`. Changes to calculation methods produce a new engine version string. Results are tagged with the engine version used.

### Simulation input snapshot (immutable)

Each `SimulationRun` owns an immutable `SimulationInputSnapshot` deep-copied at execution start. The snapshot captures **all** relevant versioned inputs:

- Building aggregate id + revision
- ElectricalInstallation aggregate id + revision
- EnergySystem aggregate id + revision
- WeatherDataset version id + source + date range + variables
- Calculation method version + engine version
- Equipment ratings (from EquipmentDefinitions at snapshot time)
- Appliance schedules and diversity factors
- Timestep (hourly MVP)
- PV array orientation, tilt, module specs
- Inverter, battery, grid connection specs

The snapshot is read-only after creation. A snapshot hash is stored for integrity verification.

### Re-run and staleness

- Editing a `SimulationScenario` creates a new scenario revision; previous runs and results are untouched.
- Each new execution creates a new `SimulationRun` with a new immutable snapshot.
- Results derived from superseded inputs are flagged `stale`. Stale results are excluded from reports by default and may be re-run on demand.
- Finished runs are immutable. Results are reproducible only against the exact snapshot + engine version.

---

## 3. Minimum Information for Reproducibility

To reproduce a simulation, the following must be preserved and accessible:

1. Immutable weather dataset version (source, id, date range, variables, temporal resolution)
2. Calculation method version + engine version
3. Full input snapshot (building/electrical/energy revisions, equipment ratings, schedules, timestep)
4. SimulationRun id and status
5. Provenance of all significant inputs

Without all five items, reproducibility cannot be guaranteed.

---

## 4. Mathematical Consistency vs Independent Validation

- **Mathematical consistency** (energy balance closure, SOC bounds, sign conventions, non-negative power) is verified by unit tests and run-time checks. It is necessary but **not sufficient** for independent engineering validation.
- **Independent engineering validation** requires cross-checking against a second implementation, published data, or measured results. A calculation remains labelled **unvalidated** until such evidence is recorded.
- Consistency checks never substitute for independent validation. No calculation claims validation without evidence.

---

## 5. Engineering Assurance Output Categories

Every simulation/report output carries one of three categories. The application never automatically assigns professional approval.

| Category | Meaning | Permitted Use |
|----------|---------|---------------|
| Educational estimate | Illustrative, for learning | Teaching, exploration only |
| Preliminary engineering assessment | Early-stage sizing and option comparison | Requires engineering review before design use |
| Professionally reviewed output | Reviewed by a qualified engineer | May inform installation decisions |

No simulation result or compatibility check implies installation safety, certification, or regulatory compliance. A disclaimer appears on all outputs.

---

**End of data provenance and versioning.** No application code included.