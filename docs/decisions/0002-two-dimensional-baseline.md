# ADR 0002: Begin with a two-dimensional plane-strain bicrystal

Status: accepted, 2026-06-24.

## Decision

Use a minimal 2D plane-strain bicrystal with an analytical rigid circular abrasive as the first physical model.

## Rationale

This is the smallest model that can isolate contact, a grain-boundary crossing, region assignment, local refinement, and output requests. It supports fast data checks before introducing 3D cost or ambiguous removal physics.

## Consequences

- It cannot reproduce three-dimensional lateral flow, realistic abrasive shape, or quantitative removal volume.
- Conclusions must be limited to model response and trends until 3D validation exists.
- Damage, deletion, Voronoi structure, and parameter sweeps remain later milestones.

