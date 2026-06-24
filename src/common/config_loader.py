"""Load and validate JSON configuration without importing Abaqus."""

import json
from copy import deepcopy
from pathlib import Path

from .paths import find_project_root
from .validation import (
    ConfigValidationError,
    validate_baseline_config,
    validate_materials_config,
    validate_orientations_config,
)


class ConfigLoadError(RuntimeError):
    """Raised when a configuration file cannot be read or decoded."""


def load_json(path):
    """Read a JSON object from *path* with actionable errors."""
    json_path = Path(path)
    if not json_path.is_file():
        raise ConfigLoadError("Configuration file does not exist: {}".format(json_path))
    try:
        with json_path.open("r", encoding="utf-8") as stream:
            value = json.load(stream)
    except json.JSONDecodeError as exc:
        raise ConfigLoadError(
            "Invalid JSON in {} at line {}, column {}: {}".format(
                json_path, exc.lineno, exc.colno, exc.msg
            )
        ) from exc
    except OSError as exc:
        raise ConfigLoadError(
            "Unable to read configuration {}: {}".format(json_path, exc)
        ) from exc
    if not isinstance(value, dict):
        raise ConfigLoadError("Configuration root must be a JSON object: {}".format(json_path))
    return value


def _inside_root(root, relative_path):
    candidate = (root / relative_path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ConfigLoadError(
            "Referenced configuration escapes project root: {}".format(relative_path)
        ) from exc
    return candidate


def load_case_bundle(config_path, project_root=None):
    """Load a baseline case and its material/orientation references.

    Returned data contains only configuration values; resolved filesystem paths
    are not embedded, keeping case hashing portable across machines.
    """
    root = (
        Path(project_root).resolve()
        if project_root is not None
        else find_project_root(Path(config_path).resolve().parent)
    )
    case = load_json(config_path)
    validate_baseline_config(case)

    materials = load_json(_inside_root(root, case["references"]["materials"]))
    validate_materials_config(materials)

    bundle = {
        "case_config": deepcopy(case),
        "materials_config": materials,
    }
    if case["features"]["orientation_enabled"]:
        orientations = load_json(_inside_root(root, case["references"]["orientations"]))
        validate_orientations_config(orientations)
        selected = case["orientation_selection"]
        if selected not in orientations["orientation_sets"]:
            raise ConfigValidationError("orientation_selection {!r} is not defined".format(selected))
        bundle["orientations_config"] = orientations
    return bundle
