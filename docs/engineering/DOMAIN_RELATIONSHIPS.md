# Domain Relationships

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `DOMAIN_ENTITY_CATALOGUE.md`, `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md`, `DOMAIN_DATA_FLOW.md`

---

## 1. Relationship Categories

Three relationship types are strictly separated and must never be conflated:

| Category | Meaning | Example |
|----------|---------|---------|
| Physical placement | Where an item sits in the building | EquipmentInstance → SpatialPlacement → Room |
| Electrical connectivity | How an item is wired to the installation | EquipmentInstance → ElectricalConnection → Circuit / ElectricalPoint |
| Energy-system connectivity | How an item participates in energy flows | EnergyComponent → Port → Connection → Port |

An `EquipmentInstance` may have zero, one, or more of these relationships independently.

---

## 2. Ownership and Cardinality

### Project → aggregates (by ID reference)

```
Project 1:N Building
Project 1:N ElectricalInstallation
Project 1:N EnergySystem
Project 1:N SimulationScenario
Project 1:1 Site (MVP)
```

References preserve aggregate identity and revision: `(aggregate_type, id, version, revision)`.

### Building spatial graph

```
Building 1:N Floor
Floor 1:N Room
Room 0:N SpatialPlacement
Building 1:N Wall
Building 1:N Door
Building 1:N Window
Building 1:N RoofSurface
SpatialPlacement 1:1 EquipmentInstance
```

### Electrical installation graph

```
ElectricalInstallation 1:N DistributionBoard
DistributionBoard 1:N Circuit
Circuit 1 ProtectiveDevice (MVP: one primary arrangement)
Circuit 1:N Conductor
Circuit 1:N ElectricalPoint
ElectricalPoint 1 Circuit (parent)
Circuit 0:N EquipmentInstance (via ElectricalConnection)
EquipmentInstance 0:1 ElectricalConnection
ElectricalConnection 1 Circuit OR 1 ElectricalPoint (XOR in MVP)
```

**ElectricalConnection constraint (MVP):** exactly one of `circuit_id` or `electrical_point_id` must be provided, never both. When `electrical_point_id` is supplied, its parent circuit is obtained through the `ElectricalPoint → Circuit` relationship. One active electrical connection per `EquipmentInstance`.

### Equipment model

```
EquipmentDefinition 1:N EquipmentInstance
EquipmentInstance 1 EquipmentDefinition
EquipmentInstance 0:1 SpatialPlacement
EquipmentInstance 0:1 ElectricalConnection
EquipmentInstance 0:1 EnergyComponent (1:1 in MVP when participating in energy topology)
EnergyComponent 1 EquipmentInstance
```

### Energy-system topology

```
EnergySystem 1:N EnergyComponent
EnergyComponent 1:N Port
Port 0:N Connection
Connection links exactly 2 Ports (from_port, to_port)
```

**Connection constraints:**
- `from_port_id != to_port_id`
- Ports must be compatible (port type, voltage class, phase)
- Exactly two ports per connection (point-to-point)
- Branching or shared buses modelled explicitly as bus `EnergyComponent`s with multiple ports — not implicit
- A battery is NOT assumed to connect through an inverter's AC output; the connection graph determines coupling (DC-coupled via shared DC bus/port, or AC-coupled via separate inverter)
- Connection types: `dc_string`, `ac_output`, `grid_interconnection`, `battery_link`, `bus_link`
- Directionality: `unidirectional` or `bidirectional`

### Physical mounting vs electrical connection (PV/roof)

```
RoofSurface 0:N PVArray (physical mounting: tilt, azimuth, mounting structure)
PVArray 1 EnergyComponent (electrical role)
PVArray EnergyComponent → Port (DC output) → Connection → Inverter Port (DC input)
```

The roof mounting relationship is spatial/physical; the PV→inverter link is electrical energy-flow. They are separate. A PV array may be mounted on a roof without being electrically connected.

### Energy-system / electrical-installation boundary

```
Inverter EnergyComponent → Port (AC output) → Connection → Main Distribution Board / Grid connection point
GridConnection EnergyComponent → Port (AC) → Connection → Building service entrance / Main DB
```

The distribution board is **not** duplicated as an energy component. The boundary is a point-to-point connection from the inverter AC output port (or grid connection port) to the building's main distribution board / service entrance. Building loads are served through `Circuit → ElectricalPoint → EquipmentInstance` (electrical installation graph). Individual circuit loads are not energy components unless they participate in storage/PV topology.

### Simulation relationships

```
SimulationScenario 1:N SimulationRun
SimulationRun 1:1 SimulationInputSnapshot (owned, immutable)
SimulationRun 1:N SimulationResult
SimulationScenario references versions of:
  Building, ElectricalInstallation, EnergySystem, WeatherDataset, calculation method
SimulationInputSnapshot contains deep copy of:
  All versioned inputs, equipment ratings, schedules, timestep, weather slice, calc method version
```

Editing a scenario creates a new scenario revision; previous runs and results are untouched. Each new execution creates a new run with a new immutable snapshot.

---

## 3. Mermaid Diagrams

### Aggregate cross-reference

```mermaid
graph TD
    Project[Project AR<br/>workspace / lifecycle]
    Building[Building AR<br/>spatial graph]
    Elec[ElectricalInstallation AR<br/>connectivity graph]
    Energy[EnergySystem AR<br/>topology graph]
    Scenario[SimulationScenario AR<br/>editable config, version refs]
    Run[SimulationRun AR<br/>immutable snapshot, execution]
    Result[SimulationResult<br/>outputs]
    Snapshot[SimulationInputSnapshot<br/>immutable inputs]

    Project -.->|owns, refs by id+rev| Building
    Project -.->|owns, refs by id+rev| Elec
    Project -.->|owns, refs by id+rev| Energy
    Project -.->|owns, refs by id+rev| Scenario
    Scenario -.->|references versions| Building & Elec & Energy
    Scenario --> Run
    Run -->|owns| Snapshot
    Run --> Result
```

### Equipment model (spec → instance → roles)

```mermaid
graph TD
    Def[EquipmentDefinition<br/>specification, project-scoped]
    Inst[EquipmentInstance<br/>physical item]
    Place[SpatialPlacement<br/>room + coordinates]
    Conn[ElectricalConnection<br/>circuit OR point XOR]
    Comp[EnergyComponent<br/>energy topology role]
    Port[Port<br/>DC/AC interface]

    Def -->|1:N| Inst
    Inst -->|0:1| Place
    Inst -->|0:1| Conn
    Inst -->|0:1| Comp
    Comp -->|1:N| Port
```

### Energy-system topology (port/connection graph)

```mermaid
graph TD
    ES[EnergySystem AR]
    
    subgraph Components
    PV[PV Array<br/>EnergyComponent]
    INV[Inverter<br/>EnergyComponent]
    BAT[Battery<br/>EnergyComponent]
    GRID[Grid Connection<br/>EnergyComponent]
    end

    subgraph Ports
    PV_DC[PV DC out]
    INV_DC[Inverter DC in]
    INV_AC[Inverter AC out]
    BAT_PORT[Battery port]
    GRID_PORT[Grid port]
    end

    subgraph Connections
    C1[Connection<br/>dc_string]
    C2[Connection<br/>ac_output]
    C3[Connection<br/>battery_link]
    C4[Connection<br/>grid_interconnection]
    end

    ES --> PV & INV & BAT & GRID
    PV --> PV_DC
    INV --> INV_DC & INV_AC
    BAT --> BAT_PORT
    GRID --> GRID_PORT

    PV_DC --> C1 --> INV_DC
    INV_AC --> C2 --> GRID_PORT
    BAT_PORT --> C3
    GRID_PORT --> C4
```

**Note:** The battery is not assumed to connect through the inverter AC output. `C3` (battery_link) connects the battery port directly per the topology graph. Bus components are added explicitly when branching is needed.

### Electrical installation graph

```mermaid
erDiagram
    ElectricalInstallation ||--o{ DistributionBoard : contains
    DistributionBoard ||--o{ Circuit : feeds
    Circuit ||--|| ProtectiveDevice : protected_by
    Circuit ||--o{ Conductor : uses
    Circuit ||--o{ ElectricalPoint : terminates
    Circuit }o--o{ EquipmentInstance : supplies
    ElectricalPoint }o--|| EquipmentInstance : hosts
    Circuit ||--|| ElectricalPoint : parent_of
```

### Full domain relationship overview

```mermaid
erDiagram
    Project ||--o{ Site : contains
    Project ||--o{ Building : contains
    Project ||--o{ ElectricalInstallation : contains
    Project ||--o{ EnergySystem : contains
    Project ||--o{ SimulationScenario : contains
    Building ||--o{ Floor : has
    Floor ||--o{ Room : contains
    Room ||--o{ SpatialPlacement : holds
    SpatialPlacement ||--|| EquipmentInstance : locates
    EquipmentDefinition ||--o{ EquipmentInstance : instantiated_as
    EquipmentInstance }o--|| ElectricalConnection : connected_via
    ElectricalConnection }o--|| Circuit : terminates_at
    ElectricalConnection }o--|| ElectricalPoint : plugs_into
    ElectricalInstallation ||--o{ DistributionBoard : contains
    DistributionBoard ||--o{ Circuit : feeds
    Circuit ||--|| ProtectiveDevice : protected_by
    Circuit ||--o{ Conductor : uses
    Circuit ||--o{ ElectricalPoint : terminates
    EnergySystem ||--o{ EnergyComponent : contains
    EnergyComponent ||--o{ Port : exposes
    Port }o--|| Connection : linked_by
    RoofSurface }o--|| PVArray : mounted_on
    SimulationScenario ||--o{ SimulationRun : generates
    SimulationRun ||--|| SimulationInputSnapshot : owns
    SimulationRun ||--|| SimulationResult : produces
```

---

## 4. Referential Constraints

| Constraint | Enforcement | Notes |
|------------|-------------|-------|
| Circuit → DistributionBoard | same ElectricalInstallation | Cross-aggregate check by application service |
| ElectricalPoint → Circuit | parent circuit | Point belongs to exactly one circuit |
| ElectricalConnection → Circuit/Point | XOR target in MVP | Exactly one target; point's circuit derived |
| EnergyComponent → EquipmentInstance | 1:1 | Separate devices = separate instances/components |
| Connection → Ports | compatible type/voltage/phase | Domain validation, no network solver |
| SimulationRun → SimulationInputSnapshot | 1:1 immutable | Snapshot owned by run |
| SimulationResult → SimulationRun | 1:N | Run produces results |
| WeatherDataset → Site | reference | External data source pointer |

---

## 5. Lifecycle Dependencies

- Deleting a `Circuit` requires reassignment or nulling of its `ElectricalPoint`s and `EquipmentInstance` connections (RESTRICT/SET NULL by policy).
- Deleting an `EquipmentInstance` removes its `SpatialPlacement`, `ElectricalConnection`, and `EnergyComponent` (cascade within ownership).
- A `SimulationRun` is immutable once finished; its snapshot cannot be modified.
- Editing a `SimulationScenario` bumps its revision; previous `SimulationRun`s reference the old revision and remain valid.
- Stale results (from superseded inputs) are flagged and excluded from reports by default.

---

**End of domain relationships.** No application code included.