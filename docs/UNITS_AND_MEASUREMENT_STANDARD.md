# Units and Measurement Standard

**Project:** Building Electrical and Solar Energy Modelling Platform  
**Phase:** Phase 1 — Engineering Domain Specification  
**Status:** Approved — documentation only  
**Cross-references:** `DOMAIN_ENTITY_CATALOGUE.md`, `ENGINEERING_CALCULATION_BOUNDARIES.md`

---

## 1. Unit Library

**Pint** is adopted as the Python unit library for dimensional validation and conversion. No engineering quantity is stored or processed as an unqualified floating-point value.

All engineering quantities use the `Quantity` value object: `{ value: float, unit: string }`, built on Pint. Dimensional compatibility is enforced by Pint (e.g. irradiance cannot be assigned to a power field).

---

## 2. Representation Layers

| Layer | Representation |
|-------|----------------|
| Domain (internal) | `Quantity` value objects on Pint; canonical SI-based units internally |
| Database | Canonical SI numeric value + unit string (e.g. value in W, unit "W") |
| API (JSON) | `{ "value": number, "unit": string }` or canonical value with optional `display_unit` |
| Display | Canonical → user-preferred unit at the presentation layer (frontend) |

The backend never performs implicit unit conversion. All conversions are explicit via the Pint registry.

---

## 3. Canonical Internal Units (SI-based)

| Quantity | Canonical Unit | Display Unit (example) |
|----------|---------------|------------------------|
| Power | W | kW |
| Energy | Wh | kWh |
| Voltage | V | V |
| Current | A | A |
| Frequency | Hz | Hz |
| Resistance | Ω | Ω |
| Temperature | K (stored) | °C (display) |
| Area | m² | m² |
| Length | m | m |
| Irradiance (instantaneous) | W/m² | W/m² |
| Solar irradiation (energy/area) | Wh/m² | kWh/m² |
| Time | s (stored) | h / d / min (display) |
| Battery energy capacity | Wh | kWh |

---

## 4. Battery Capacity (explicit, no hidden derivation)

Three attributes are stored independently:

| Attribute | Unit | Role |
|-----------|------|------|
| `energy_capacity` | Wh | **Canonical energy capacity**, stored directly |
| `nominal_voltage` | V | Separate specification attribute |
| `ampere_hour_capacity` | Ah | Separate specification attribute |

**Rule:** Energy capacity (Wh) is **not** derived from Ah without an explicitly defined voltage basis. Where more than one of {Wh, Ah, V} is provided, consistency is checked (Wh ≈ Ah × V) but Wh remains canonical. If only Ah and V are provided, Wh may be computed as `Ah × V` using the stated nominal voltage, and the derivation is recorded as an assumption with provenance.

---

## 5. Validation

- **Dimensional compatibility:** enforced by Pint at domain boundaries.
- **Range validation per quantity:**
  - Irradiance: 0–1500 W/m²
  - SOC: 0–100%
  - Voltage: ≥ 0 V
  - Current: ≥ 0 A
  - Power: ≥ 0 W
  - Energy: ≥ 0 Wh
  - Temperature: physically plausible range (e.g. −40 °C to +85 °C)
- **Missing or uncertain units:** `Optional[Quantity]`; optional `uncertainty` and `confidence` fields may accompany a quantity. A missing unit is never silently treated as SI.

---

## 6. Unit Conversion Rules

- Conversions occur only at API input (display → canonical) and API output (canonical → display).
- Internal calculation operates exclusively in canonical units.
- Conversion factors come from the Pint registry; no hardcoded factors in business logic.
- Temperature: stored in K, converted to °C for display via Pint offset-unit handling.

---

## 7. Provenance on Units

Every quantity with provenance records its `unit` alongside `source_type`, `source_ref`, `recorded_at`, `verification_status`, and `assumption_flag`. Unit changes are tracked as revisions.

---

**End of units and measurement standard.** No application code included.