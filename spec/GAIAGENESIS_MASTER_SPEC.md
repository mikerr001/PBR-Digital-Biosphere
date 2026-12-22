# GAIAGENESIS Master Architecture Specification

**Version:** 0.2, revised draft

This repository implementation uses the architecture baseline supplied for GAIAGENESIS as the governing specification. It is research software, not an engineering certification or operational life-support system.

## Locked commitments

- The coupled algae-crop resource cycle is the architectural core.
- Underwater and Kenyan ASAL configurations instantiate the same GAIAGENESIS interfaces.
- `ARCH_EXPLORE` is the only execution profile used here.
- `VALIDATED_WITHIN_DECLARED_DOMAIN` is evidence status for a claim or module, never a run-wide mode.
- Every run carries module statuses, claim statuses, numerical status and provenance.
- Missing provenance fails closed.
- Circadian timing, hydraulic residence, event timing and solver timestep policy are first-class.
- The repository monorepo separates upstream tools, JSON adapters and GAIAGENESIS-owned orchestration.

## Implementation boundary

The existing `pbrbiosphere` package is retained as an upstream-style PBR research implementation. `gaiagenesis.adapters.pbr02` translates scenario JSON into PBR-02 native inputs and does not rewrite PBR-02 internals.

`gaiagenesis.orchestrator` sequences adapter jobs and writes receipts. Shared-state implementation remains scoped to later coupled-domain work.

No current module, parameter set or configuration is claimed as validated. PBR-02 and PBR-04 outputs remain ARCH_EXPLORE demonstrations.

## Common scenario contracts

Principal configurations are `configs/underwater.json` and `configs/desert.json`. Required keys include geometry, external medium and boundary conditions, irradiance and light schedule, energy, initial state, duration, solver, maintenance and provenance metadata.
