# Changelog

## [0.2.0] - 2026-06-24

### Added

- Schema-v2 continuous elastic baseline and disabled anisotropic/cohesive templates.
- Complete configuration validation and 31 pure-Python unit tests.
- Reproducible plane-strain Abaqus indentation builder, isolated artifacts, data check, Explicit solve, and ODB validation.
- Decision 0004 for shared-node versus future separable cohesive topology.

### Changed

- Renamed `src/microstructure/ebSD_import.py` to `ebsd_import.py`.
- Replaced the mixed indentation/scratch Milestone 2 boundary with continuous isotropic indentation only.
- Standardized generated artifacts under `outputs/<case-name>/`.

### Verified

- Abaqus 2025 data check and Explicit Job completed for `baseline-elastic-continuous-2d-6e3a429cb6`.
- Required force/displacement and energy histories exist; displacement, initial-overclosure, model-count, and energy-ratio checks passed.

### Limitations

- Parameters remain provisional; no scratch, anisotropy, cohesive response, damage, deletion, Voronoi, or sweep is active.

## [0.1.0] - 2026-06-24

- Added environment audit, repository architecture, initial configs, pure-Python loading/validation/path/naming skeleton, and initial tests.
