# Microscale unit system

Abaqus has no built-in unit system; every input must be mutually consistent. This project fixes base display units to μm, μN, MPa, and μs.

Because `1 MPa = 1 N/mm² = 1 μN/μm²`, stress values can be entered in MPa directly when force and length use μN and μm.

The implied mass unit is:

```text
M = F T² / L
  = (1e-6 N)(1e-6 s)² / (1e-6 m)
  = 1e-12 kg
```

One density unit is therefore `1e-12 kg / (1e-6 m)³ = 1e6 kg/m³`. A physical density of 3580 kg/m³ becomes `0.00358` in the configuration.

Energy uses μN·μm. Cohesive fracture energy uses energy/area, which reduces to μN/μm and is numerically equivalent to J/m². Velocity uses μm/μs, numerically equivalent to m/s.

All conversions require unit tests before physical claims are made.

