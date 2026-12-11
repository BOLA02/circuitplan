# Domain Entity Catalogue

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `PHASE_1_ENGINEERING_DOMAIN_SPECIFICATION.md`, `DOMAIN_RELATIONSHIPS.md`, `UNITS_AND_MEASUREMENT_STANDARD.md`, `DATA_PROVENANCE_AND_VERSIONING.md`

---

## 1. Conventions

- **Entity** — domain object with identity and lifecycle; stored as a database row (ORM-mapped in implementation, not in this document).
- **Value Object (VO)** — immutable object defined by its attributes; no identity.
- **Service** — stateless domain logic that operates on entities and VOs.
- **Aggregate Root (AR)** — consistency boundary; external references point only to the root.
- All engineering quantities use the `Quantity` value object (see `UNITS_AND_MEASUREMENT_STANDARD.md`); no unqualified floating-point values.
- All significant inputs carry provenance (see `DATA_PROVENANCE_AND_VERSIONING.md`).
- Provisional reference-scenario values are marked `source_type: assumption` and `assumption_flag: true`; they are editable and never hardcoded.

---

## 2. Aggregates

### Project (Aggregate Root)

**Purpose:** Workspace, ownership, and lifecycle boundary for one engineering project. Not the root of the entire engineering graph.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Aggregate identity |
| name | String | Yes | — | User-visible project name |
| owner_id | UUID | Yes | — | References user/workspace (auth deferred) |
| created_at | DateTime | Yes | — | Creation timestamp |
| revised_at | DateTime | Yes | — | Last revision timestamp |
| revision | Integer | Yes | — | Optimistic concurrency version |
| active_scenario_id | UUID | No | — | References SimulationScenario |

**Relationships:** owns (by ID reference) Building, ElectricalInstallation, EnergySystem, SimulationScenario.

**Validation:** name non-empty; revision increments on any aggregate-level change.

**Lifecycle:** Created on project setup. Revised when any child aggregate changes. Active scenario may be switched.

---

### Building (Aggregate Root)

**Purpose:** Spatial model of a building — floors, rooms, walls, doors, windows, roof surfaces.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Aggregate identity |
| project_id | UUID | Yes | — | References Project |
| revision | Integer | Yes | — | Optimistic concurrency version |
| total_area | Quantity | Derived | m² | Sum of floor areas; read-only |
| storeys | Integer | Yes | — | Number of floors (MVP: 1) |

**Internal entities:** Floor, Room, Wall, Door, Window, RoofSurface.

**Validation:** total_area >= 0; storeys >= 1 (MVP: =1).

**Lifecycle:** Loaded as a spatial graph. Revisions bump on structural change.

---

### Floor (Entity within Building aggregate)

**Purpose:** One level of the building.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity within building |
| building_id | UUID | Yes | — | References Building |
| index | Integer | Yes | — | Floor number (0 = ground) |
| name | String | Yes | — | User-visible name |
| height | Quantity | Yes | m | Floor-to-floor height |

**Relationships:** contains 0:N Room.

---

### Room / Space (Entity within Building aggregate)

**Purpose:** Enclosed space within a floor.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity within building |
| floor_id | UUID | Yes | — | References Floor |
| name | String | Yes | — | User-visible name |
| room_type | Enum | Yes | — | e.g. bedroom, kitchen, living, bathroom |
| area | Quantity | Yes | m² | Floor area |
| volume | Quantity | Derived | m³ | area × height |

**Relationships:** holds 0:N SpatialPlacement.

**Validation:** area > 0.

---

### Wall / Door / Window / RoofSurface (Entities within Building aggregate)

**Purpose:** Spatial building elements with geometry.

**Common attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| building_id / floor_id / room_id | UUID | Yes | — | Parent reference |
| geometry | Geometry | Yes | — | Polygon/lines (presentation-layer friendly) |
| area | Quantity | Derived | m² | From geometry |

**RoofSurface additional:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| tilt | Quantity | Yes | deg | Roof tilt from horizontal |
| azimuth | Quantity | Yes | deg | Roof orientation from north |
| mounting_type | Enum | No | — | e.g. flush, rack, ground |

**Validation:** geometry valid (non-self-intersecting); area > 0.

**Note:** RoofSurface physical mounting relationship to PVArray is separate from electrical connection (see `DOMAIN_RELATIONSHIPS.md`).

---

### ElectricalInstallation (Aggregate Root)

**Purpose:** Electrical connectivity model — distribution boards, circuits, protective devices, conductors, points.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Aggregate identity |
| project_id | UUID | Yes | — | References Project |
| revision | Integer | Yes | — | Optimistic concurrency version |
| phase_system | Enum | Yes | — | single-phase (MVP), three-phase (reserved) |
| main_voltage | Quantity | Yes | V | Nominal installation voltage |

**Internal entities:** DistributionBoard, Circuit, ProtectiveDevice, Conductor, ElectricalPoint.

**Validation:** main_voltage > 0; phase_system valid.

**MVP limitation:** single-phase only; one primary protective-device arrangement per circuit (documented limitation; multiple protective devices per circuit reserved for later).

---

### DistributionBoard (Entity within ElectricalInstallation aggregate)

**Purpose:** Distribution board / consumer unit.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| installation_id | UUID | Yes | — | References ElectricalInstallation |
| name | String | Yes | — | User-visible label |
| location | String | No | — | Physical location text |
| main_rating | Quantity | Yes | A | Main protective device rating |
| phase_system | Enum | Yes | — | single-phase (MVP) |

**Relationships:** feeds 1:N Circuit.

---

### Circuit (Entity within ElectricalInstallation aggregate)

**Purpose:** Electrical circuit downstream of a distribution board.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| db_id | UUID | Yes | — | References DistributionBoard |
| name | String | Yes | — | User-visible label (e.g. "Kitchen sockets") |
| phase_system | Enum | Yes | — | single-phase (MVP) |
| rated_current | Quantity | Yes | A | Circuit protective device rating |
| conductor_size | Quantity | Yes | mm² | Conductor cross-sectional area |
| conductor_material | Enum | Yes | — | e.g. copper |
| conductor_length | Quantity | Yes | m | Estimated conductor run length |

**Relationships:** protected by 1 ProtectiveDevice; uses 1:N Conductor; terminates 1:N ElectricalPoint; supplies 0:N EquipmentInstance (via ElectricalConnection).

**MVP limitation:** one primary protective-device arrangement per circuit. Protection coordination, fault analysis, voltage drop are out of scope.

---

### ProtectiveDevice (Entity within ElectricalInstallation aggregate)

**Purpose:** MCB / RCD / fuse protecting a circuit.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| circuit_id | UUID | Yes | — | References Circuit |
| device_type | Enum | Yes | — | MCB, RCD, fuse, combined |
| rated_current | Quantity | Yes | A | Rated current |
| trip_curve_ref | String | No | — | Reference to manufacturer trip curve |
| breaking_capacity | Quantity | No | A | Short-circuit breaking capacity |

**Validation:** rated_current > 0.

**Note:** No regulatory or protection-coordination rules are implemented or claimed.

---

### Conductor (Entity within ElectricalInstallation aggregate)

**Purpose:** Circuit conductor specification.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| circuit_id | UUID | Yes | — | References Circuit |
| size | Quantity | Yes | mm² | Cross-sectional area |
| material | Enum | Yes | — | copper, aluminium |
| length | Quantity | Yes | m | Run length |
| insulation_rating | Quantity | No | °C | Insulation temperature rating |

---

### ElectricalPoint (Entity within ElectricalInstallation aggregate)

**Purpose:** Termination point on a circuit (socket outlet, switch, junction box).

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| circuit_id | UUID | Yes | — | References Circuit (parent circuit) |
| point_type | Enum | Yes | — | socket, switch, junction |
| location | String | No | — | Physical location text |
| room_id | UUID | No | — | References Room (informational) |

**Relationships:** terminates on 1 Circuit; may host 0:1 EquipmentInstance via ElectricalConnection.

**Validation:** circuit_id required; point belongs to exactly one circuit.

---

### EnergySystem (Aggregate Root)

**Purpose:** Energy-system topology — PV, inverter, battery, grid connection, and their ports/connections.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Aggregate identity |
| project_id | UUID | Yes | — | References Project |
| revision | Integer | Yes | — | Optimistic concurrency version |

**Internal entities:** EnergyComponent, Port, Connection.

**Validation:** at least one grid connection or one generation source required for simulation.

---

### EnergyComponent (Entity within EnergySystem aggregate)

**Purpose:** An energy-system element with ports (PV array, inverter, battery, grid connection, AC/DC bus).

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| energy_system_id | UUID | Yes | — | References EnergySystem |
| equipment_instance_id | UUID | Yes | — | References EquipmentInstance (1:1) |
| component_type | Enum | Yes | — | pv_array, inverter, battery, grid_connection, bus |
| rated_power | Quantity | Yes | W | Nameplate rated power |

**Relationships:** exposes 1:N Port; linked 0:N Connection.

**Identity rule:** One physical equipment instance has exactly one EnergyComponent when it participates in energy-system topology. Separate physical devices receive separate instances and components. A hybrid inverter is one component with multiple ports (e.g. DC input, AC output). The EnergyComponent does not duplicate specification data from EquipmentDefinition; it references the EquipmentInstance.

**MVP limitation:** distribution board is NOT duplicated as an energy component. The energy-system/electrical-installation boundary is a point-to-point connection (inverter AC output → main DB / grid connection point).

---

### Port (Entity within EnergySystem aggregate)

**Purpose:** Electrical interface on an EnergyComponent.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| component_id | UUID | Yes | — | References EnergyComponent |
| port_type | Enum | Yes | — | DC, AC |
| phase | Enum | Yes | — | L1, L2, L3, N, DC+ , DC− |
| nominal_voltage | Quantity | Yes | V | Nominal port voltage |
| rated_current | Quantity | Yes | A | Rated port current |
| direction | Enum | Yes | — | input, output, bidirectional |

**Relationships:** linked 0:N Connection.

**Validation:** nominal_voltage > 0; rated_current > 0; direction valid for component type.

---

### Connection (Entity within EnergySystem aggregate)

**Purpose:** Link between two compatible ports representing an energy-flow path.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| energy_system_id | UUID | Yes | — | References EnergySystem |
| from_port_id | UUID | Yes | — | References Port |
| to_port_id | UUID | Yes | — | References Port |
| connection_type | Enum | Yes | — | dc_string, ac_output, grid_interconnection, battery_link, bus_link |
| electrical_characteristics | JSON | No | — | Optional resistance, length, etc. |
| directionality | Enum | Yes | — | unidirectional, bidirectional |
| status | Enum | Yes | — | planned, active, decommissioned |

**Validation:** from_port_id != to_port_id; ports compatible (type, voltage class, phase); exactly two ports per connection. Branching/shared buses modelled explicitly as bus components with multiple ports — not implicit. A battery is NOT assumed to connect through an inverter's AC output; the connection graph determines coupling.

---

### SimulationScenario (Aggregate Root)

**Purpose:** Editable named configuration of inputs for one simulation variant. References selected model versions.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Aggregate identity |
| project_id | UUID | Yes | — | References Project |
| name | String | Yes | — | Scenario name |
| description | String | No | — | User notes |
| is_base | Boolean | Yes | — | Whether this is the base scenario |
| building_version | Integer | Yes | — | Building aggregate revision referenced |
| electrical_version | Integer | Yes | — | ElectricalInstallation aggregate revision referenced |
| energy_version | Integer | Yes | — | EnergySystem aggregate revision referenced |
| weather_dataset_version | String | Yes | — | WeatherDataset version referenced |
| calc_method_version | String | Yes | — | Calculation method/engine version referenced |
| created_at | DateTime | Yes | — | |
| revised_at | DateTime | Yes | — | |

**Relationships:** generates 1:N SimulationRun.

**Ownership:** References versions (mutable configuration). Does NOT own an immutable snapshot. Editing a scenario creates a new revision; previous runs and results are untouched.

---

### SimulationRun (Aggregate Root)

**Purpose:** One simulation execution. Owns the immutable input snapshot.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Aggregate identity |
| scenario_id | UUID | Yes | — | References SimulationScenario |
| status | Enum | Yes | — | queued, running, completed, failed, stale |
| started_at | DateTime | No | — | |
| finished_at | DateTime | No | — | |
| engine_version | String | Yes | — | Calculation engine version used |
| input_snapshot_id | UUID | Yes | — | References immutable SimulationInputSnapshot |

**Relationships:** produces 1:N SimulationResult.

**Ownership:** Owns the immutable snapshot. Each new execution creates a new run with a new snapshot. Editing a scenario does not modify previous runs or results.

---

### SimulationInputSnapshot (Value Object / entity owned by SimulationRun)

**Purpose:** Immutable deep copy of all inputs used in one execution.

**Contents (immutable):**

- Building version id and revision
- ElectricalInstallation version id and revision
- EnergySystem version id and revision
- WeatherDataset version id, source, date range, variables
- Calculation method version and engine version
- Equipment ratings (from EquipmentDefinitions at snapshot time)
- Appliance schedules and diversity factors
- Timestep (hourly for MVP)
- PV array orientation, tilt, module specs
- Inverter, battery, grid connection specs

**Validation:** snapshot hash stored for integrity; snapshot is read-only after creation.

---

### SimulationResult (Entity owned by SimulationRun)

**Purpose:** Outputs of one simulation run.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| run_id | UUID | Yes | — | References SimulationRun |
| time_series | JSON | Yes | — | Per-timestep outputs (kW/kWh as appropriate) |
| aggregate_energy | JSON | Yes | — | Totals: generation, consumption, import, export, losses, unmet, curtailment |
| battery_soc_series | JSON | Yes | — | SOC % per timestep |
| generated_at | DateTime | Yes | — | |
| assurance_category | Enum | Yes | — | educational, preliminary, professionally_reviewed |

**Validation:** energy balance closure check (within tolerance); SOC within 0–100%.

---

## 3. Entities (non-aggregate)

### Site

**Purpose:** Geographic and climatic context for a project.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| project_id | UUID | Yes | 1:1 | References Project |
| address | String | No | — | |
| latitude | Quantity | Yes | deg | |
| longitude | Quantity | Yes | deg | |
| climate_zone | String | No | — | |
| weather_dataset_id | UUID | No | — | References WeatherDataset (external reference) |

**Validation:** coordinates valid; one site per project (MVP).

---

### SpatialPlacement (Entity)

**Purpose:** Physical location of an equipment instance within a room.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| instance_id | UUID | Yes | — | References EquipmentInstance |
| room_id | UUID | No | — | References Room (optional; instance may be unplaced) |
| x | Quantity | Yes | m | X coordinate |
| y | Quantity | Yes | m | Y coordinate |
| z | Quantity | Yes | m | Z coordinate / height |
| mounting | String | No | — | e.g. wall, floor, ceiling, rack |
| orientation | Quantity | No | deg | Facing direction |

**Constraints:** one instance → zero or one placement. Separate association from ElectricalConnection.

---

### EquipmentDefinition (Entity, project-scoped in MVP)

**Purpose:** Reusable equipment specification. One definition supports multiple instances.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| project_id | UUID | Yes | — | References Project (scoped in MVP) |
| manufacturer | String | Yes | — | |
| model | String | Yes | — | |
| category | Enum | Yes | — | appliance, lighting, fan, motor, inverter, pv_module, battery, protective_device, other |
| rated_values | JSON | Yes | — | Category-specific ratings with units |
| datasheet_ref | String | No | — | Document reference |
| datasheet_doc_id | UUID | No | — | Stored document reference |
| provenance | Provenance VO | Yes | — | Source attribution |

**Validation:** name/manufacturer/model non-empty; rated_values consistent with category.

**MVP:** project-scoped. Shared global catalogue reserved for later.

---

### EquipmentInstance (Entity)

**Purpose:** Physical item of equipment within a project. References one definition.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| project_id | UUID | Yes | — | References Project |
| equipment_definition_id | UUID | Yes | — | References EquipmentDefinition |
| serial_number | String | No | — | |
| commissioning_date | Date | No | — | |
| operating_condition | Enum | No | — | new, used, refurbished |

**Relationships:** 0:1 SpatialPlacement; 0:1 ElectricalConnection; 0:1 EnergyComponent.

**Constraints:** may exist without placement (spare) and without electrical connection (uninstalled). One active electrical connection per instance (MVP).

---

### ElectricalConnection (Entity)

**Purpose:** Connection of an equipment instance to the electrical installation.

**Attributes:**

| Attribute | Type | Required | Units | Notes |
|-----------|------|----------|-------|-------|
| id | UUID | Yes | — | Identity |
| instance_id | UUID | Yes | — | References EquipmentInstance |
| circuit_id | UUID | Exactly one of circuit_id / electrical_point_id | — | References Circuit |
| electrical_point_id | UUID | Exactly one of circuit_id / electrical_point_id | — | References ElectricalPoint |
| phase_assignment | Enum | No | — | L1, L2, L3, N (MVP: single-phase) |

**Constraints (MVP):** exactly one connection target — either `circuit_id` XOR `electrical_point_id`, never both. When `electrical_point_id` is supplied, its parent circuit is obtained through the point's relationship to Circuit. One active connection per EquipmentInstance.

**Separation:** SpatialPlacement and ElectricalConnection are separate associations; neither owns the other.

---

### Appliance / lighting / load group distinction

- **Appliance specification** = `EquipmentDefinition` with category `appliance` (ratings, schedule, diversity factor).
- **Appliance instance** = `EquipmentInstance` of that definition, optionally with `SpatialPlacement` (room) and `ElectricalConnection` (circuit/point).
- **Lighting (MVP)** = circuit-level load group attached to a `Circuit`, not per-fixture instances. Individual fixture instances may be added later as `EquipmentInstance`s of category `lighting`.
- **Circuit-level load group** = load definition attached to a `Circuit`, distinct from `EquipmentInstance`. Used for lighting and other distributed loads where per-fixture modelling is unnecessary.

---

## 4. Value Objects

### Quantity

`{ value: float, unit: string }` built on Pint. Canonical SI internally. Used for all engineering numbers.

### LoadProfile

Time-indexed power series (timestamp → kW) with metadata (timestep, source, provenance).

### EnergyBalance

Totals: generation, consumption, import, export, losses, unmet, curtailment, Δ stored energy (kWh).

### Coordinate

`{ x, y, z }` in metres.

### Polygon

Ordered list of Coordinates representing a geometry boundary.

### Dimensions

`{ width, height, depth }` in metres.

### Rating

`{ nominal, min, max, tolerance }` with units.

### Provenance

`{ source_type, source_ref, recorded_at, unit, verification_status, assumption_flag }`

- `source_type` ∈ { measured, manufacturer_spec, user_specified, assumption, estimate } (verified is NOT a source type)
- `verification_status` ∈ { unverified, reviewer_approved, site_verified } — independent of source_type

### SimulationSnapshot

Immutable serialized input set (see SimulationInputSnapshot above).

---

## 5. Services (domain)

| Service | Responsibility |
|---------|----------------|
| LoadAssessmentService | Connected load, demand, consumption, time-series profiles |
| SolarGenerationService | PV generation calculation |
| BatteryService | Battery charge/discharge, SOC trajectory |
| GridService | Grid import/export, energy balance, unmet demand |
| SimulationEngine | Orchestrates time-stepping, snapshots, reproducibility |
| ReportService | Assemble engineering report |

Services are domain-layer; orchestrated by application services. No implementation code in this document.

---

## 6. External References

- `WeatherDataset` — data may live outside the database; DB holds pointer + cache. Source: PVGIS (first candidate), NASA POWER (under evaluation).
- Manufacturer datasheets — stored as documents; specs referenced, not hardcoded.

---

## 7. Lifecycle Summary

| Object | Created | Revised | Deleted | Immutable after |
|--------|---------|---------|---------|-----------------|
| Project | setup | any change | cascade | never |
| Building | spatial modelling | structural change | cascade | never |
| ElectricalInstallation | electrical modelling | connectivity change | cascade | never |
| EnergySystem | energy modelling | topology change | cascade | never |
| SimulationScenario | scenario creation | version reference change | cascade | never |
| SimulationRun | execution start | status only | no | completed runs |
| SimulationResult | run completion | never | no | always |
| SimulationInputSnapshot | run start | never | no | always |

---

**End of entity catalogue.** No application code included.