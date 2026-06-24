# Baseline parameter register

Last reviewed: 2026-06-24.

No scientific source has yet been accepted into this project. Every value below is a numerical placeholder marked `provisional`; it must not be cited as measured MgAl2O4 behavior.

| Parameter | Config value | Unit | Orientation/applicability | Source | Validation status |
| --- | ---: | --- | --- | --- | --- |
| Spinel density | 0.00358 | mass unit/μm³ | Milestone 2 isotropic baseline | `SRC-PENDING-SPINEL-ISOTROPIC` | provisional |
| Isotropic Young's modulus | 250000 | MPa | Milestone 2 continuous baseline | `SRC-PENDING-SPINEL-ISOTROPIC` | provisional |
| Isotropic Poisson ratio | 0.26 | dimensionless | Milestone 2 continuous baseline | `SRC-PENDING-SPINEL-ISOTROPIC` | provisional |
| C11 | 280000 | MPa | cubic crystal axes | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| C12 | 155000 | MPa | cubic crystal axes | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| C44 | 155000 | MPa | cubic crystal axes | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| Cohesive penalty stiffness | 1000000 | MPa/μm | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional |
| Normal strength | 1000 | MPa | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional, inactive while damage is disabled |
| Shear strength | 1000 | MPa | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional, inactive while damage is disabled |
| Fracture energy | 0.02 | μN/μm | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional, inactive while damage is disabled |
| Friction coefficient | 0.1 | dimensionless | abrasive/workpiece | no accepted source | provisional |
| Baseline friction coefficient | 0.0 | dimensionless | Milestone 2 indentation | numerical control | provisional |
| Abrasive radius | 2.0 | μm | Milestone 2 indentation | numerical control | provisional |
| Initial clearance | 0.05 | μm | Milestone 2 indentation | numerical control | provisional |
| Indentation depth | 0.10 | μm | Milestone 2 indentation | numerical control | provisional |
| Indentation duration | 0.20 | μs | Milestone 2 indentation | selected after energy check, no mass scaling | provisional |
| Grain A Euler angles | 0, 0, 0 | degree | Bunge ZXZ | synthetic control | provisional |
| Grain B Euler angles | 45, 35.264, 0 | degree | Bunge ZXZ | synthetic contrast | provisional |

The density conversion is documented in `docs/theory/unit_system.md`. Before Milestone 4, accepted literature must record full citation, temperature, sample condition, crystal axes, uncertainty, and any conversion. Before Milestone 5, cohesive values require a calibration strategy rather than arbitrary crack tuning.
