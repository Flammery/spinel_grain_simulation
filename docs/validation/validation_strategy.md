# Validation strategy

Validation grows with model complexity and never relies on contour plots or Job completion alone.

## Required sequence

1. Pure-Python configuration and unit tests in ordinary and Abaqus Python.
2. Abaqus noGUI geometry/model generation, structure audit, CAE save, and INP write.
3. Abaqus data check with logs preserved.
4. Minimal Explicit elastic solve only after data check completion.
5. ODB open and required field/history existence checks.
6. Geometry endpoint, initial overclosure, reaction force, final displacement, and model-count checks.
7. Energy checks before any physical interpretation.
8. Mesh/reference regression before adding scratch or other physics.

## Milestone 2 acceptance

- Required ODB histories: RF2, U2, ALLIE, ALLKE, ALLAE, ALLFD, ALLDMD, ETOTAL.
- Positive configured clearance and Abaqus `.sta` marker `No unresolved initial node-face overclosures found`.
- Final RP U2 and reconstructed abrasive center agree with configured formulas within `1e-5` relative or `1e-6 μm` absolute tolerance.
- Maximum `|RF2| > 0` and CPRESS exists, demonstrating active contact.
- Maximum kinetic/internal energy and artificial/internal energy ratios are reported; the current project screening threshold is 5% for each.
- Expected structure: 2 Parts, 7 part Sets, 2 part Surfaces, 1 Material, 1 Section, 2 assignments, 1 abrasive interaction, 0 grain-boundary interactions, 3 BCs, 1 non-initial Step.

## Observed result

For `baseline-elastic-continuous-2d-6e3a429cb6`, data check and Explicit solve completed; the ODB has 11 frames. The final displacement check, initial-overclosure check, contact-force check, and structure audit passed. Maximum kinetic/internal energy ratio is `1.23075056e-4`; maximum artificial/internal energy ratio is `6.44929452e-3`. ALLFD and ALLDMD are present and zero, as expected for frictionless contact with damage disabled. Both ratio checks pass the 5% screening criterion.

This validates the numerical workflow, not the provisional material values. Next validation must establish mesh convergence and compare load–displacement/contact pressure with an accepted elastic reference.
