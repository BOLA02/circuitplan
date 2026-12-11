# Engineering Calculation Boundaries

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `DOMAIN_ENTITY_CATALOGUE.md`, `UNITS_AND_MEASUREMENT_STANDARD.md`, `DATA_PROVENANCE_AND_VERSIONING.md`, `DOMAIN_RELATIONSHIPS.md`

---

## 1. Calculation Engine Principles

- The calculation engine is a **pure-Python domain module** (NumPy/SciPy, Pint for units), independent of FastAPI and the frontend.
- No formulas are invented or claimed as validated engineering methods without evidence.
- Every calculation module distinguishes:
  1. **Mathematical consistency checks** — internal self-checks (energy balance, sign conventions, SOC bounds, non-negative power). Verified by unit tests.
  2. **Independent engineering reference validation** — cross-check against a second implementation, published data, or measured results. Requires external evidence.
- A calculation remains **labelled unvalidated** when adequate independent evidence is unavailable. Absence of evidence = unvalidated, not validated.
- All inputs and outputs carry explicit units via the `Quantity` value object (Pint-based). No unqualified floating-point values.

---

## 2. Calculation Module Contracts

### 2.1 Connected Load and Demand

| Item | Specification |
|------|---------------|
| Purpose | Sum appliance ratings, apply diversity factors, produce connected load (kW), demand (kW), and daily energy (kWh/day) |
| Inputs | Appliance rated power (W), quantity, diversity factor (dimensionless), schedule flags |
| Outputs | Connected load (kW), demand (kW), estimated daily energy (kWh/day) |
| Required units | W → kW, kWh/day |
| Assumptions | Diversity factors are user-specified, not standards-based; coincident load not modelled beyond diversity |
| Validation | Non-negative values; ratings within plausible ranges; diversity factor 0–1 |
| Dependencies | asset (EquipmentDefinition/Instance), building |
| Known limitations | No coincidence-factor standards; no harmonic or power-factor correction beyond user-specified PF |

**Reference test case:** Single appliance 1000 W, diversity 0.8 → connected 1 kW, demand 0.8 kW. Expected tolerance: exact arithmetic.

---

### 2.2 Time-Series Load Profile

| Item | Specification |
|------|---------------|
| Purpose | Produce kW per timestep from appliance schedules and calendar |
| Inputs | Appliance schedules (on/off or power per timestep), calendar, timestep (hourly MVP) |
| Outputs | LoadProfile: kW per timestep |
| Required units | kW per timestep; timestep in h |
| Assumptions | Deterministic schedules; appliance power constant when on |
| Validation | Timestamps monotonic; power values non-negative |
| Dependencies | asset |
| Known limitations | No stochastic occupancy; no weather-dependent loads (e.g. cooling) |

**Reference test case:** One 100 W load on for 2 h at hourly timestep → [0, 100, 100, 0, ...] W. Tolerance: exact.

---

### 2.3 PV Generation (Hourly MVP Model)

| Item | Specification |
|------|---------------|
| Purpose | Model PV DC generation and inverter AC output from irradiance, temperature, and array/inverter specs |
| Inputs | Plane-of-array irradiance (W/m²), ambient temperature (°C), module specs (rated power, temperature coefficient), array orientation/tilt, inverter specs (rated AC power, efficiency curve), array losses |
| Outputs | DC power (kW) per timestep, AC power (kW) per timestep after inverter efficiency and clipping, daily PV energy (kWh) |
| Required units | W/m², °C, kW, kWh |
| Assumptions | Hourly timestep; plane-of-array irradiance model; module temperature estimated from ambient and irradiance; inverter efficiency curve user-specified; clipping at inverter rated AC power |
| Validation | Irradiance ≥ 0; AC output ≤ inverter rated power; DC → AC efficiency ≤ 100% |
| Dependencies | weather, energy (PVArray, Inverter EnergyComponents) |
| Known limitations | No shading model; no spectral effects; no soiling model beyond user-specified loss; inverter efficiency curve not validated against measured data |

**Reference test case:** To be defined during solar model specification (see open decision on solar calculation scope). Expected tolerance: ±5 % vs hand calculation under clear-sky assumptions (to be confirmed).

**PVLib evaluation:** PVLib will be evaluated against these requirements, not adopted as a mandatory dependency prematurely.

---

### 2.4 Battery Charge/Discharge and SOC

| Item | Specification |
|------|---------------|
| Purpose | Model battery state of charge trajectory and energy charged/discharged |
| Inputs | Initial SOC (%), energy capacity (Wh, canonical), nominal voltage (V), Ah capacity (separate spec), max charge power (W), max discharge power (W), round-trip efficiency or charge/discharge efficiencies |
| Outputs | SOC (%) per timestep, energy charged (kWh), energy discharged (kWh), charge/discharge power (kW) per timestep |
| Required units | Wh (energy capacity canonical), V, Ah, W, %, kWh |
| Assumptions | Charge and discharge energy measured at battery terminals (see energy-balance sign convention); no simultaneous charge/discharge in same timestep (MVP); no degradation; efficiency constant or curve |
| Validation | SOC clamped 0–100%; charge/discharge power within limits; energy charged ≥ 0; energy discharged ≥ 0 |
| Dependencies | energy (Battery EnergyComponent) |
| Known limitations | No temperature dependence; no calendar/cycle aging; no depth-of-life modelling |

**Reference test case:** 5 kWh battery, 50% initial SOC, charge 1 kWh at 90% efficiency → SOC increases by (1 kWh × 0.9 / 5 kWh) × 100 = 18 percentage points → 68%. Tolerance: exact within rounding.

---

### 2.5 Grid Import/Export and Energy Balance

| Item | Specification |
|------|---------------|
| Purpose | Compute net grid exchange, conversion/system losses, unmet demand, curtailment |
| Inputs | Load consumption (kW/kWh), PV generation (kW/kWh), battery charge/discharge (kW/kWh), grid import/export limits (kW), conversion losses, system losses |
| Outputs | Grid import (kW/kWh), grid export (kW/kWh), unmet demand (kW/kWh), curtailed generation (kW/kWh), total losses (kWh), energy stored change (kWh) |
| Required units | kW, kWh |
| Assumptions | Priority order user-configurable (e.g. load → battery → grid); export limited by grid export limit; import limited by grid import limit |
| Validation | Import ≥ 0, export ≥ 0, unmet ≥ 0, curtailed ≥ 0; energy balance closes within tolerance |
| Dependencies | solar, storage, load |
| Known limitations | No tariff optimisation; no time-of-use; no voltage or frequency constraints |

**Reference test case:** Load 2 kWh, PV 1 kWh, battery discharge 0.5 kWh → grid import 0.5 kWh (assuming no losses). Tolerance: exact.

---

### 2.6 Simulation Engine

| Item | Specification |
|------|---------------|
| Purpose | Orchestrate time-stepping across load, solar, battery, and grid modules; produce reproducible results |
| Inputs | Immutable SimulationInputSnapshot (all versioned inputs: building, electrical, energy, weather, equipment ratings, schedules, timestep, calc method version) |
| Outputs | SimulationResult: time series, aggregate energy, battery SOC series, assurance category |
| Required units | Per output module |
| Assumptions | Deterministic given a frozen snapshot; hourly timestep MVP |
| Validation | Snapshot hash integrity; energy balance closure; SOC bounds; run status transitions valid |
| Dependencies | load, solar, storage, grid, weather |
| Known limitations | Reproducible only against the exact snapshot + engine version; no network solver |

**Reference test case:** Same snapshot run twice → identical results (bitwise where floating-point allows). Tolerance: deterministic equality.

---

## 3. Energy-Balance Specification

### Sign convention (per timestep)

All energies are integrated over the timestep (kWh). Powers are instantaneous or average within the timestep (kW).

Positive (into the system / available):
- `E_pv_gen` — PV generation (DC, before inverter losses)
- `E_grid_import` — energy imported from grid
- `E_batt_discharge` — energy discharged from battery (at battery terminals)

Negative (out of the system / consumed):
- `E_load` — building load consumption
- `E_grid_export` — energy exported to grid
- `E_batt_charge` — energy charged into battery (at battery terminals)
- `E_losses_conversion` — conversion losses (inverter DC→AC, battery round-trip portion)
- `E_losses_system` — system losses (wiring, standby, etc.)
- `E_curtailed` — PV generation curtailed (excess not used/stored/exported)
- `E_unmet` — load not served (unmet demand)

### Battery stored-energy calculation (separate from bus balance)

```
ΔE_batt_stored = E_batt_charge × η_charge − E_batt_discharge / η_discharge
```

- Charge/discharge energy measured **at the battery terminals**.
- `η_charge`, `η_discharge` are efficiencies (≤ 1).
- `ΔE_batt_stored` is the change in stored energy (kWh), added to previous stored energy, clamped to [0, energy_capacity_Wh].
- Battery energy is **not** double-counted: `E_batt_charge` and `E_batt_discharge` appear once in the bus balance and once in the stored-energy update, with consistent terminal measurement.

### Electrical bus energy balance

```
E_pv_gen + E_grid_import + E_batt_discharge
  = E_load + E_batt_charge + E_grid_export + E_losses + E_curtailed + E_unmet + ΔE_batt_stored
```

Where `E_losses = E_losses_conversion + E_losses_system`.

Rearranged as residual:
```
E_unmet = E_pv_gen + E_grid_import + E_batt_discharge
          − E_load − E_batt_charge − E_grid_export − E_losses − E_curtailed − ΔE_batt_stored
```

`E_unmet ≥ 0` by construction (clamped); if the RHS is negative, excess is assigned to curtailment or export first per priority rules.

### Distinctions documented

- **Power vs energy:** kW is instantaneous/average within a timestep; kWh is energy integrated over the timestep. Timestep = 1 h for MVP, so numerical kW and kWh values coincide per timestep but remain conceptually distinct.
- **Load served vs unmet demand:** `E_load_served = E_load − E_unmet`. These are tracked separately.
- **Curtailment vs unmet:** Curtailment is excess PV not used/stored/exported. Unmet demand is load not served. They are distinct outputs.

---

## 4. Validation Strategy

### Tier 1 — Mathematical consistency (self-checks)

| Check | Module | Method |
|-------|--------|--------|
| Non-negative power/energy | All | Assert outputs ≥ 0 where physically required |
| SOC bounds 0–100% | Battery | Clamp and assert |
| AC ≤ inverter rating | Solar | Assert inverter AC output ≤ rated AC power |
| DC→AC efficiency ≤ 1 | Solar | Assert η ≤ 1 |
| Energy balance closure | Grid/balance | Assert residual within tolerance (e.g. ±0.5%) |
| Timestamps monotonic | Load profile | Assert sorted |
| Import/export ≥ 0 | Grid | Assert |
| No simultaneous charge/discharge | Battery | Assert not both > 0 in same timestep |

### Tier 2 — Independent engineering reference validation

| Module | Required evidence | Status |
|--------|-------------------|--------|
| Connected load/demand | Hand calculation or spreadsheet cross-check | To be performed |
| PV generation | Cross-check vs PVLib or published example | Under evaluation (PVLib not mandatory) |
| Battery | Hand calculation vs known charge/discharge | To be performed |
| Grid/balance | Conservation check + hand calculation | To be performed |
| Simulation engine | Reproducibility (same snapshot → same result) | To be performed |

A module is **unvalidated** until Tier 2 evidence is recorded. No module claims validation without evidence.

---

## 5. Known Limitations (aggregate)

- No electrical network solver, load flow, or fault calculation.
- No protection coordination.
- No voltage-drop calculation.
- No shading, spectral, or soiling models beyond user-specified losses.
- No battery degradation or aging.
- No tariff or time-of-use optimisation.
- No stochastic occupancy or weather-dependent loads.
- No regulatory compliance claims.

---

**End of engineering calculation boundaries.** No application code included.