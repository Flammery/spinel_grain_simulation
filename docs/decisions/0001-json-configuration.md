# ADR 0001: JSON configuration as the parameter source of truth

Status: accepted, 2026-06-24.

## Decision

Use versioned JSON for all user-editable geometry, material, orientation, loading, mesh, output, and Job values. Load and validate it in `src/common` before Abaqus imports occur.

## Rationale

JSON is available in ordinary and Abaqus Python without third-party packages, is deterministic after canonical serialization, and makes each case reviewable in Git. Referenced configurations remain project-relative and are incorporated into the case digest.

## Consequences

- Comments cannot be embedded in JSON; explanatory metadata uses explicit fields and documentation.
- Schema changes require a version increment and migration decision.
- Generated manifests must preserve the complete resolved bundle.

