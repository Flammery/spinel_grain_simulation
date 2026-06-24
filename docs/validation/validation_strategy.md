# Validation strategy

Validation grows with model complexity and never relies on contour plots alone.

## Required sequence

1. Pure-Python configuration, unit conversion, orientation, and naming tests.
2. Abaqus noGUI geometry/model-generation checks.
3. Abaqus data check with reference and set validation.
4. Small elastic solver integration case.
5. Uniform material and identical-grain symmetry controls.
6. Frictionless/frictional, mesh, speed, and mass-scaling comparisons.
7. Grain-boundary strength and orientation sensitivity only after their features exist.
8. Result regression only after a physical/numerical baseline is justified.

## Explicit acceptance evidence

Every nominally quasi-static report must include internal, kinetic, artificial strain, contact, damage dissipation, and total energy histories, plus the kinetic/internal energy ratio. Contact penetration, reaction-force sign, displacement endpoints, dimensions, and mesh statistics must be checked automatically.

No solver or physical validation has yet run. The only completed Abaqus validation is the empty in-memory CAE environment smoke test.

