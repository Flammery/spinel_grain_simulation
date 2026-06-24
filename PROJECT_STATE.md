# Project state

Last updated: 2026-06-24 (Asia/Hong_Kong)

## Current milestone

Milestone 2 — minimal continuous elastic indentation model, complete as an engineering/numerical baseline. No material-removal physics has been implemented.

## Completed

- Split the mixed baseline into one executable continuous-elastic config and two disabled future templates.
- Enforced schema-v2 units, provenance status, geometry, contact, amplitude, CPE4R, precision, output, scratch-path, inclined-boundary, and Bunge-angle validation.
- Renamed `ebSD_import.py` to `ebsd_import.py`; no references required changes.
- Implemented one plane-strain partitioned Part with shared grain-boundary nodes, identical isotropic material in both regions, an analytical rigid circular profile, positive initial clearance, one Explicit indentation Step, minimal supports, hard contact, local refinement, and separated outputs.
- Implemented isolated case artifacts, CAE/INP writing, data check, Explicit submission, log-preserving status evidence, ODB opening, required-history checks, displacement checks, and energy ratios.
- Added grain-boundary topology decision 0004 and updated project documentation.

## Verified

- Abaqus MCP unavailable; local CLI used as required.
- Abaqus 2025; embedded Python 3.10.5; ordinary Python 3.12.7.
- Ordinary Python: 31/31 unit tests passed.
- Abaqus Python: 31/31 unit tests passed (one non-failing NumPy loader `ImportWarning`).
- `python -m compileall -q src scripts tests`: passed.
- noGUI geometry/model generation: completed.
- CAE: saved; INP: written; CPE4R found in INP.
- Abaqus data check: `COMPLETED` from `.log` + `.sta`; no unresolved initial node-face overclosures.
- Abaqus/Explicit solver: `COMPLETED` from `.log` + `.sta`; ODB opened successfully.
- ODB: 11 frames; RF2/U2 and ALLIE/ALLKE/ALLAE/ALLFD/ALLDMD/ETOTAL histories present; ALLFD/ALLDMD are zero as expected.
- Final U2 `-0.1500001848 μm`; expected `-0.15 μm`; final center check passed.
- Maximum `|RF2|` is nonzero; contact field contains CPRESS.
- Maximum kinetic/internal energy ratio: `1.23075056e-4` (passes 5% project check).
- Maximum artificial/internal energy ratio: `6.44929452e-3` (passes 5% project check).
- Model audit: 2 Parts, 7 part Sets, 2 Surfaces, 1 Material, 1 Section, 2 Section assignments, 1 abrasive contact interaction, 0 grain-boundary interactions, 3 BCs, 1 non-initial Step.

## Latest successful case

`baseline-elastic-continuous-2d-6e3a429cb6`

Artifacts and preserved logs are under `outputs/<case-name>/`; large generated products are ignored by Git.

## Limitations and risks

1. Elastic modulus, Poisson ratio, density, dimensions, duration, and depth are provisional placeholders, not validated MgAl2O4 parameters.
2. The current shared-node boundary cannot separate and provides no grain-boundary constitutive response.
3. The run verifies a small numerical case only; mesh convergence, load-depth regression, and comparison with an analytical indentation solution remain undone.
4. General-contact CPRESS is present, but no detailed contact-pressure or substrate stress regression criterion exists yet.
5. Anisotropy, scratch, cohesive response, damage, deletion, Voronoi, and parameter sweeps remain disabled/unimplemented.

## Single next priority

Add a Milestone 2 regression benchmark for the continuous elastic indentation case: mesh-convergence plus load–displacement/contact-pressure comparison against an accepted elastic reference, without adding new physics.

## Runnable commands

```powershell
python -m unittest discover -s tests/unit -v
abaqus python -m unittest discover -s tests/unit -v
python -m compileall -q src scripts tests
abaqus cae noGUI=scripts/build_model.py
abaqus cae noGUI=scripts/validate_case.py
```
