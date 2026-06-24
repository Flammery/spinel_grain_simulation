# Project state

Last updated: 2026-06-24 (Asia/Hong_Kong)

## Current milestone

Milestone 1 — engineering skeleton, complete. The next permitted work is the scoped Milestone 2 minimal model.

## Completed work

- Initialized a new Git repository in the requested workspace.
- Completed and committed Milestone 0 environment audit (`5d94d15`).
- Created the approved directory/module layout.
- Added baseline, material, orientation, and disabled sweep JSON files.
- Implemented Abaqus-independent loading, validation, paths, and deterministic naming.
- Added unit tests and Milestone 2 implementation plan.
- Completed a focused Milestone 1 commit; its hash is available from `git log`.

## Verified

- `abaqus information=release`: Abaqus 2025.
- `abaqus python`: Python 3.10.5.
- Ordinary `python`: Python 3.12.7.
- FlexNet server `27800@Flamery` and CAE/Standard/Explicit features visible.
- Corrected CAE noGUI smoke script created an in-memory model and wrote a success marker.
- Ordinary Python 3.12.7: 12/12 unit tests passed.
- Abaqus Python 3.10.5: 12/12 unit tests passed (one non-failing Abaqus NumPy loader `ImportWarning`).
- `python -m compileall -q src scripts tests`: passed.
- Deterministic baseline case name at this revision: `bicrystal-baseline-2d-1ab8a9cf25`.

## Failed or blocked

- Abaqus MCP is unavailable in this session; local CLI is the documented substitute.
- DSLS query fails because no DSLS server file is configured; FlexNet succeeds.
- C++ and Fortran compilers are not detected; UMAT/VUMAT compilation is blocked.
- No Standard or Explicit Job, data check, INP export, ODB open, or ODB extraction has run.
- All material/cohesive/orientation values remain provisional and unverified.

## Single next priority

Begin only Milestone 2.0–2.2: preflight, data contracts, and geometry/assembly generation. Do not add damage or deletion.

## Latest runnable commands

```powershell
python -m unittest discover -s tests/unit -v
abaqus python -m unittest discover -s tests/unit -v
abaqus cae noGUI=scripts/audit_abaqus_environment.py
```

## Latest successful case

No physical simulation case exists. Latest successful environment case:
`EnvironmentAuditSmokeTest` (in-memory empty CAE model; no CAE/INP/Job/ODB).

## Known risks

1. Abaqus Python compatibility can differ from ordinary Python despite both being Python 3.
2. License feature visibility has not yet been validated by a real solver Job.
3. Two-dimensional scratch assumptions may not represent three-dimensional chip formation.
4. Provisional stiffness, density, cohesive, and orientation values must not be reported as validated MgAl2O4 behavior.
5. Explicit quasi-static energy and rate sensitivity criteria remain to be implemented.
