# Domain Data Flow

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md`, `DOMAIN_ENTITY_CATALOGUE.md`, `DOMAIN_RELATIONSHIPS.md`, `ENGINEERING_CALCULATION_BOUNDARIES.md`, `DATA_PROVENANCE_AND_VERSIONING.md`

---

## 1. End-to-End Data Flow

The following sequence describes the flow from project creation to engineering report generation. Each step identifies the aggregates, entities, and calculation modules involved.

```
1. Project creation
   → Create Project (workspace boundary). Set name, owner, provisional reference values
   (editable, assumption-flagged: area, occupancy, location, estimated consumption).
   → Create Site (coordinates, climate zone).
   Domain: Project, Site.

2. Site selection / weather dataset
   → Choose weather data source (PVGIS first candidate; NASA POWER under evaluation;
     neither declared validated).
   → Link WeatherDataset reference to Site.
   Domain: WeatherDataset.

3. Building modelling
   → Create Building; add Floors, Rooms, Walls, Doors, Windows, RoofSurfaces.
   → Validate geometry and area.
   Domain: Building aggregate.

4. Electrical installation modelling
   → Create ElectricalInstallation; add DistributionBoards, Circuits, ProtectiveDevices,
     Conductors, ElectricalPoints.
   → MVP: single-phase; one primary protective-device arrangement per circuit.
   Domain: ElectricalInstallation aggregate.

5. Equipment and appliance placement
   → Create EquipmentDefinitions (specifications, project-scoped).
   → Create EquipmentInstances (physical items).
   → Assign SpatialPlacement (room + coordinates) — physical placement.
   → Assign ElectricalConnection (circuit XOR electrical point) — electrical connectivity.
   → Placement and connection are independent; neither implies the other.
   Domain: asset (EquipmentDefinition, EquipmentInstance, SpatialPlacement, ElectricalConnection).

6. Load assessment
   → Connected load, demand, consumption; time-series load profile (kW per timestep).
   Domain: load module; inputs from asset + building.

7. Solar system configuration
   → Create EnergySystem; add EnergyComponents (PV array, inverter, battery, grid connection).
   → Define Ports and Connections (topology graph). Battery not assumed via inverter AC output.
   → PV array may reference RoofSurface for physical mounting (separate from electrical).
   Domain: EnergySystem aggregate.

8. Compatibility validation
   → Validate port compatibility (type, voltage, phase).
   → Sizing guidance (warnings, not hard blocks). No compliance claims.
   Domain: energy + electrical boundary.

9. Simulation
   → Create SimulationScenario (editable config; references model versions).
   → Create SimulationRun with immutable SimulationInputSnapshot (all versioned inputs:
     building/electrical/energy revisions, weather dataset version, calc method version,
     equipment ratings, schedules, timestep).
   → Execute calculation engine (deterministic given snapshot).
   → Store SimulationResult.
   Domain: simulation aggregate.

10. Scenario comparison
    → Compare SimulationResults across scenarios (inputs, assumptions, outputs).
    Domain: simulation + reporting.

11. Engineering report
    → Assemble inputs, assumptions, provenance, results into report (JSON first; PDF later).
    → Apply assurance category (educational / preliminary / professionally reviewed).
    → Disclaimer: no safety, certification, or regulatory compliance implied.
    Domain: reporting module.
```

---

## 2. Mermaid Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI API
    participant App as Application Services
    participant Dom as Domain Layer
    participant Calc as Calculation Engine
    participant DB as PostgreSQL

    U->>API: Create project (name, provisional values)
    API->>App: Create Project + Site
    App->>DB: Persist Project, Site

    U->>API: Model building (floors, rooms, roof)
    API->>App: Create Building aggregate
    App->>DB: Persist Building

    U->>API: Model electrical installation (DBs, circuits)
    API->>App: Create ElectricalInstallation aggregate
    App->>DB: Persist ElectricalInstallation

    U->>API: Place equipment (definition, instance, placement, connection)
    API->>App: Create EquipmentInstance + SpatialPlacement + ElectricalConnection
    App->>DB: Persist asset entities

    U->>API: Configure energy system (PV, inverter, battery, grid)
    API->>App: Create EnergySystem + Components + Ports + Connections
    App->>DB: Persist EnergySystem

    U->>API: Request load assessment
    API->>App: Invoke LoadAssessmentService
    App->>Calc: Connected load, demand, profile (Pint units)
    Calc-->>App: LoadProfile (kW per timestep)
    App->>DB: Persist results

    U->>API: Create scenario + run simulation
    API->>App: Create SimulationScenario + SimulationRun with immutable snapshot
    App->>Calc: Execute engine on snapshot
    Calc-->>App: SimulationResult (time series, energy balance, SOC)
    App->>DB: Persist Run + Result + Snapshot

    U->>API: Compare scenarios
    API->>App: Diff SimulationResults
    App-->>API: Comparison data

    U->>API: Generate report
    API->>App: Assemble EngineeringReport (JSON)
    App->>DB: Persist Report
    API-->>U: Report + assurance category + disclaimer
```

---

## 3. Data Flow by Domain Module

| Step | Module | Input | Output |
|------|--------|-------|--------|
| Project creation | Project | user input | Project, Site |
| Weather | WeatherDataset | source selection | dataset reference |
| Building | Building | geometry | Building aggregate |
| Electrical | ElectricalInstallation | connectivity | ElectricalInstallation aggregate |
| Equipment | asset | definitions, instances, placement, connection | EquipmentInstance, SpatialPlacement, ElectricalConnection |
| Load assessment | load | ratings, schedules | LoadProfile, connected load, demand |
| Solar config | energy | components, ports, connections | EnergySystem aggregate |
| Compatibility | energy + electrical | port compatibility | warnings/guidance |
| Simulation | simulation | snapshot | Run, Result, Snapshot |
| Comparison | simulation | results | scenario diff |
| Report | reporting | results, provenance | EngineeringReport (JSON) |

---

## 4. Separation of Concerns in Data Flow

- **3D visual objects** (Three.js / React Three Fiber) are presentation-layer only; they never carry engineering business logic or modify domain entities.
- **Physical placement** (SpatialPlacement) flows through the building/spatial domain.
- **Electrical connectivity** (ElectricalConnection → Circuit) flows through the electrical domain.
- **Energy-system connectivity** (Port → Connection) flows through the energy domain.
- The three streams converge only at the `EquipmentInstance`, which references all three independently.

---

## 5. Immutability and Reproducibility in Flow

- `SimulationInputSnapshot` is frozen at run start; no subsequent edit to building/electrical/energy/scenario affects it.
- Each new execution creates a new run and snapshot; previous runs and results remain valid.
- Weather dataset version and calculation method version are part of the snapshot.
- Stale results (from superseded inputs) are flagged and excluded from reports by default.

---

**End of domain data flow.** No application code included.