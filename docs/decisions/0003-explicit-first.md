# ADR 0003: Use Abaqus/Explicit for the baseline loading sequence

Status: provisional acceptance, 2026-06-24.

## Decision

Plan the indentation-and-scratch baseline in Abaqus/Explicit. Keep the decision reversible until a minimal Job, energy balance, speed sensitivity, and mass-scaling sensitivity are verified.

## Rationale

The intended path includes evolving contact and later damage/deletion, for which Explicit is a practical incremental route. This is not evidence that a provisional loading speed is quasi-static.

## Consequences

- Every run must report kinetic/internal energy ratio plus artificial, contact, damage, and total energy.
- Loading speed and mass scaling require sensitivity checks.
- Standard remains a possible comparison path if Explicit cannot meet the validation criteria.

