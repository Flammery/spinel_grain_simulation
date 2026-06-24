# AGENTS.md

## Project purpose

This repository develops reproducible Abaqus simulations for grain-scale
material removal and grain print-through in polycrystalline MgAl2O4 spinel.

Use the Abaqus MCP when it is actually available. Never assume MCP tool names
or successful Abaqus execution. Inspect available tools and report observed
results. When the MCP is unavailable, use the local Abaqus command line and
record that substitution.

## Mandatory workflow

Before modifying code:

1. Read this file.
2. Read `ARCHITECTURE.md`.
3. Read `PROJECT_STATE.md`.
4. Read `PLANS.md`.
5. Check `git status`.
6. Inspect files relevant to the task.
7. Confirm Abaqus and its embedded Python versions when compatibility matters.

For substantial changes, update `PLANS.md` before implementation.

After modifying code:

1. Run relevant tests.
2. Run the smallest applicable Abaqus validation case when available.
3. Update `PROJECT_STATE.md`.
4. Update affected documentation.
5. Report changed files, tests, Abaqus jobs, and unresolved risks.

## Architectural boundaries

- `configs`: user-editable JSON configuration only.
- `src/common`: reusable code independent of Abaqus.
- `src/microstructure`: grain geometry, orientation, EBSD, and Voronoi logic.
- `src/materials`: material definitions, damage laws, and cohesive interfaces.
- `src/abaqus_model`: Abaqus model construction only.
- `src/jobs`: job creation, submission, and monitoring only.
- `src/postprocess`: ODB reading and result processing only.
- `scripts`: thin user-facing entry points.
- `abaqus_plugins`: UMAT, VUMAT, and compiled subroutines only.
- `tests`: tests and reference cases only.
- `docs`: theory, decisions, parameter sources, and validation.
- `outputs`: generated simulation outputs only.
- `tmp`: disposable temporary files only.

Do not duplicate functionality across directories. Do not add modules outside
this structure without updating `ARCHITECTURE.md` and explaining the reason.

## Single-source-of-truth rules

- Geometry, material, process, and job parameters belong in configuration.
- Parameter provenance belongs in `docs/parameter_sources`.
- Naming rules belong in `src/common/naming.py`.
- Paths belong in `src/common/paths.py`.
- Unit conventions belong in `README.md` and the configuration metadata.
- Each Abaqus operation has one canonical implementation.
- Never maintain competing scripts for the same model.

Avoid filenames such as `final.py`, `final2.py`, `new_model.py`,
`test_new.py`, `backup.py`, and `temp_final.py`.

## Abaqus scripting rules

- Every CAE model must be reproducible from scripts.
- Manual CAE edits used for investigation must be transferred into source.
- Never hard-code absolute paths.
- Do not edit generated INP files as the permanent solution.
- Do not claim a job succeeded unless completion is confirmed.
- Preserve solver logs for failed jobs.
- Validate sets, surfaces, sections, interactions, and outputs before submission.
- Derive unique model and job names from case configuration.
- Never overwrite existing results silently.
- Keep Abaqus imports out of pure-Python modules.
- Stay compatible with the detected Abaqus embedded Python version.
- Do not add third-party dependencies until availability is verified.

## Modelling discipline

Add complexity in this order: geometry, elastic contact, stable indentation,
stable scratching, bicrystal orientation contrast, cohesive boundary,
intragranular damage, element deletion, polycrystal, parameter sweep.

Each stage requires a minimal case, an expected qualitative result, a pass/fail
criterion, a validation output, and documented assumptions. Stress
concentration is not proof of removal; job completion is not proof of physical
correctness. Label every physical parameter `measured`, `literature-derived`,
`calibrated`, `estimated`, or `provisional`.

## Units and Explicit checks

The baseline uses micrometre, micro-newton, MPa, and microsecond. Convert
density, energy, velocity, and fracture parameters consistently and test the
conversions.

For Explicit, extract internal, kinetic, artificial strain, contact, damage
dissipation, and total energy. For nominally quasi-static cases report the
kinetic-to-internal-energy ratio. Do not tune mass scaling, speed, or damping
merely to obtain job completion.

## Testing, documentation, and Git

Keep pure-Python unit, Abaqus generation, data-check, solver integration, and
result-regression tests distinct. Never remove or weaken a test to pass a
change. Keep `README.md`, `ARCHITECTURE.md`, `PLANS.md`, `PROJECT_STATE.md`,
`CHANGELOG.md`, and applicable `docs` records current.

Preserve user changes, do not rewrite existing commits, make focused milestone
commits, and do not commit large generated Abaqus artifacts by default. Before
completion, show Git status and list changed files.

