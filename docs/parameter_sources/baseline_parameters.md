# Baseline parameter register

Last reviewed: 2026-06-24.

No scientific source has yet been accepted into this project. Every value below is a numerical placeholder marked `provisional`; it must not be cited as measured MgAl2O4 behavior.

| Parameter | Config value | Unit | Orientation/applicability | Source | Validation status |
| --- | ---: | --- | --- | --- | --- |
| Spinel density | 0.00358 | mass unit/μm³ | baseline bulk | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| C11 | 280000 | MPa | cubic crystal axes | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| C12 | 155000 | MPa | cubic crystal axes | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| C44 | 155000 | MPa | cubic crystal axes | `SRC-PENDING-SPINEL-ELASTIC` | provisional |
| Cohesive penalty stiffness | 1000000 | MPa/μm | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional |
| Normal strength | 1000 | MPa | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional, inactive while damage is disabled |
| Shear strength | 1000 | MPa | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional, inactive while damage is disabled |
| Fracture energy | 0.02 | μN/μm | generic grain boundary | `SRC-PENDING-GRAIN-BOUNDARY` | provisional, inactive while damage is disabled |
| Friction coefficient | 0.1 | dimensionless | abrasive/workpiece | no accepted source | provisional |
| Grain A Euler angles | 0, 0, 0 | degree | Bunge ZXZ | synthetic control | provisional |
| Grain B Euler angles | 45, 35.264, 0 | degree | Bunge ZXZ | synthetic contrast | provisional |

The density conversion is documented in `docs/theory/unit_system.md`. Before Milestone 4, accepted literature must record full citation, temperature, sample condition, crystal axes, uncertainty, and any conversion. Before Milestone 5, cohesive values require a calibration strategy rather than arbitrary crack tuning.

