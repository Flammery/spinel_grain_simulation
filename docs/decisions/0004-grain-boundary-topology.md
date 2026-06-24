# 0004 — Grain-boundary topology by milestone

Status: accepted, 2026-06-24.

## Decision

Milestone 2 uses one two-dimensional deformable Part partitioned into Grain A and Grain B. The partition edge is the grain boundary. Nodes on that edge are shared, so displacement is continuous and no grain-boundary traction-separation law, seam, contact pair, cohesive section, damage variable, or element deletion is active.

Milestone 5 will replace this topology with two separable grain surfaces or an Abaqus seam before any cohesive response is enabled. That change requires its own minimal case and validation; it must not be introduced by editing the Milestone 2 INP.

Surface cohesive behavior places a traction-separation law directly between two opposing surfaces and does not create a finite-thickness material region. Solid cohesive elements instead create a meshed interphase with a constitutive thickness and require compatible connectivity to the neighboring solids. `nominal_thickness` is therefore meaningful only for the solid-cohesive-element alternative; it has no effect in a surface cohesive formulation.

## Consequences

- `baseline_elastic_continuous_2d.json` must keep `cohesive_enabled: false`.
- The current model contains one solid Section, two Section assignments, and zero grain-boundary interactions.
- `bicrystal_cohesive_2d.json` is a disabled Milestone 5 template and is not executable in the current workflow.
- The continuous Milestone 2 result cannot validate grain-boundary separation, strength, fracture energy, or damage.
