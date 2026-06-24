"""Validation helpers for user-editable project configuration.

This module deliberately has no Abaqus or third-party imports so it can run in
both ordinary Python and Abaqus' embedded Python.
"""

import math


class ConfigValidationError(ValueError):
    """Raised when a configuration value is missing or invalid."""


PARAMETER_STATUSES = {
    "measured",
    "literature-derived",
    "calibrated",
    "estimated",
    "provisional",
}


def _value(config, dotted_path):
    current = config
    traversed = []
    for key in dotted_path.split("."):
        traversed.append(key)
        if not isinstance(current, dict) or key not in current:
            raise ConfigValidationError(
                "Missing required configuration key: " + ".".join(traversed)
            )
        current = current[key]
    return current


def _number(config, dotted_path, minimum=None, maximum=None, strict_min=False):
    value = _value(config, dotted_path)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigValidationError("{} must be a number".format(dotted_path))
    if not math.isfinite(float(value)):
        raise ConfigValidationError("{} must be finite".format(dotted_path))
    if minimum is not None:
        invalid = value <= minimum if strict_min else value < minimum
        if invalid:
            operator = ">" if strict_min else ">="
            raise ConfigValidationError(
                "{} must be {} {}".format(dotted_path, operator, minimum)
            )
    if maximum is not None and value > maximum:
        raise ConfigValidationError(
            "{} must be <= {}".format(dotted_path, maximum)
        )
    return value


def _integer(config, dotted_path, minimum=None):
    value = _value(config, dotted_path)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigValidationError("{} must be an integer".format(dotted_path))
    if minimum is not None and value < minimum:
        raise ConfigValidationError(
            "{} must be >= {}".format(dotted_path, minimum)
        )
    return value


def _text(config, dotted_path):
    value = _value(config, dotted_path)
    if not isinstance(value, str) or not value.strip():
        raise ConfigValidationError(
            "{} must be a non-empty string".format(dotted_path)
        )
    return value


def validate_baseline_config(config):
    """Validate the Milestone 1 bicrystal case configuration.

    Args:
        config: Parsed JSON mapping.

    Returns:
        The original mapping for convenient call chaining.

    Raises:
        ConfigValidationError: If a required value is missing or inconsistent.
    """
    if not isinstance(config, dict):
        raise ConfigValidationError("Baseline configuration must be a JSON object")

    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only schema_version 1 is supported")

    _text(config, "case.name")
    _integer(config, "case.random_seed", minimum=0)
    expected_units = {
        "length": "um",
        "force": "uN",
        "stress": "MPa",
        "time": "us",
    }
    for key, expected in expected_units.items():
        actual = _text(config, "units." + key)
        if actual != expected:
            raise ConfigValidationError(
                "units.{} must be {!r}, got {!r}".format(key, expected, actual)
            )

    if _text(config, "model.name") != "BicrystalScratch2D":
        raise ConfigValidationError("model.name must be 'BicrystalScratch2D'")
    if _text(config, "model.analysis") != "explicit":
        raise ConfigValidationError("The baseline model must use explicit analysis")
    if _text(config, "model.kinematics") != "plane_strain":
        raise ConfigValidationError("The baseline model must use plane_strain")

    width = _number(config, "geometry.workpiece.width_um", minimum=0, strict_min=True)
    height = _number(config, "geometry.workpiece.height_um", minimum=0, strict_min=True)
    if _integer(config, "geometry.grain_count", minimum=1) != 2:
        raise ConfigValidationError("The bicrystal baseline requires grain_count = 2")
    boundary_x = _number(config, "geometry.grain_boundary.x_um", minimum=0)
    _number(config, "geometry.grain_boundary.angle_deg", minimum=-75, maximum=75)
    if _text(config, "geometry.grain_boundary.angle_reference") != "from_vertical":
        raise ConfigValidationError(
            "geometry.grain_boundary.angle_reference must be 'from_vertical'"
        )
    _number(
        config,
        "geometry.grain_boundary.nominal_thickness_um",
        minimum=0,
        strict_min=True,
    )
    radius = _number(config, "geometry.abrasive.radius_um", minimum=0, strict_min=True)
    start_x = _number(config, "geometry.abrasive.start_x_um", minimum=0)
    if not 0 < boundary_x < width:
        raise ConfigValidationError("Grain boundary x position must lie inside workpiece")
    if start_x >= width:
        raise ConfigValidationError("Abrasive start x must lie inside workpiece width")

    depth = _number(config, "loading.indentation_depth_um", minimum=0, strict_min=True)
    distance = _number(config, "loading.scratch_distance_um", minimum=0, strict_min=True)
    indentation_time = _number(
        config, "loading.indentation_duration_us", minimum=0, strict_min=True
    )
    scratch_time = _number(
        config, "loading.scratch_duration_us", minimum=0, strict_min=True
    )
    velocity = _number(
        config, "loading.scratch_velocity_um_per_us", minimum=0, strict_min=True
    )
    if depth >= min(radius, height):
        raise ConfigValidationError(
            "Indentation depth must be smaller than abrasive radius and workpiece height"
        )
    if start_x + distance > width:
        raise ConfigValidationError("Scratch path extends beyond workpiece width")
    expected_velocity = distance / scratch_time
    if not math.isclose(velocity, expected_velocity, rel_tol=1e-9, abs_tol=1e-12):
        raise ConfigValidationError(
            "Scratch velocity must equal scratch_distance_um / scratch_duration_us"
        )

    _number(config, "contact.friction_coefficient", minimum=0, maximum=2)
    global_size = _number(config, "mesh.global_size_um", minimum=0, strict_min=True)
    boundary_size = _number(
        config, "mesh.grain_boundary_size_um", minimum=0, strict_min=True
    )
    if boundary_size > global_size:
        raise ConfigValidationError(
            "mesh.grain_boundary_size_um must not exceed mesh.global_size_um"
        )
    _text(config, "mesh.element_type")

    total_time = indentation_time + scratch_time
    for key in ("field_interval_us", "history_interval_us"):
        interval = _number(config, "output." + key, minimum=0, strict_min=True)
        if interval > total_time:
            raise ConfigValidationError("output.{} exceeds total step time".format(key))
    _integer(config, "job.cpus", minimum=1)
    _number(config, "job.memory_percent", minimum=1, maximum=100)
    _text(config, "job.name_prefix")

    references = _value(config, "references")
    if not isinstance(references, dict):
        raise ConfigValidationError("references must be an object")
    for key in ("materials", "orientations"):
        _text(config, "references." + key)
    return config


def validate_materials_config(config):
    """Validate material and cohesive parameter metadata and ranges."""
    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only materials schema_version 1 is supported")
    _text(config, "materials.spinel.elastic.type")
    for key in ("c11_mpa", "c12_mpa", "c44_mpa"):
        _number(config, "materials.spinel.elastic." + key, minimum=0, strict_min=True)
    c11 = _value(config, "materials.spinel.elastic.c11_mpa")
    c12 = _value(config, "materials.spinel.elastic.c12_mpa")
    c44 = _value(config, "materials.spinel.elastic.c44_mpa")
    if not (c11 > abs(c12) and c11 + 2.0 * c12 > 0 and c44 > 0):
        raise ConfigValidationError("Cubic elastic constants violate stability conditions")
    _number(config, "materials.spinel.density_mass_per_um3", minimum=0, strict_min=True)
    _number(config, "interfaces.grain_boundary.penalty_stiffness_mpa_per_um", minimum=0, strict_min=True)
    _number(config, "interfaces.grain_boundary.normal_strength_mpa", minimum=0, strict_min=True)
    _number(config, "interfaces.grain_boundary.shear_strength_mpa", minimum=0, strict_min=True)
    _number(config, "interfaces.grain_boundary.fracture_energy_un_per_um", minimum=0, strict_min=True)

    for group in ("materials", "interfaces"):
        for name, item in _value(config, group).items():
            status = item.get("status")
            if status not in PARAMETER_STATUSES:
                raise ConfigValidationError(
                    "{}.{}.status must be one of {}".format(
                        group, name, sorted(PARAMETER_STATUSES)
                    )
                )
    return config


def validate_orientations_config(config):
    """Validate grain orientation names and Bunge Euler-angle triplets."""
    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only orientations schema_version 1 is supported")
    sets = _value(config, "orientation_sets")
    if not isinstance(sets, dict) or not sets:
        raise ConfigValidationError("orientation_sets must be a non-empty object")
    for set_name, grains in sets.items():
        if not isinstance(grains, dict) or not grains:
            raise ConfigValidationError(
                "orientation_sets.{} must be a non-empty object".format(set_name)
            )
        for grain_name, angles in grains.items():
            if not isinstance(angles, list) or len(angles) != 3:
                raise ConfigValidationError(
                    "Orientation {}.{} must contain three Euler angles".format(
                        set_name, grain_name
                    )
                )
            for angle in angles:
                if isinstance(angle, bool) or not isinstance(angle, (int, float)):
                    raise ConfigValidationError("Euler angles must be numeric")
                if not math.isfinite(float(angle)) or not 0 <= angle <= 360:
                    raise ConfigValidationError("Euler angles must be in [0, 360]")
    return config


def validate_parameter_sweep_config(config):
    """Validate the disabled/enabled Cartesian sweep template structure."""
    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only sweep schema_version 1 is supported")
    enabled = _value(config, "enabled")
    if not isinstance(enabled, bool):
        raise ConfigValidationError("enabled must be a boolean")
    _text(config, "base_config")
    if _text(config, "strategy") != "cartesian":
        raise ConfigValidationError("Only cartesian sweep strategy is supported")
    parameters = _value(config, "parameters")
    if not isinstance(parameters, dict) or not parameters:
        raise ConfigValidationError("parameters must be a non-empty object")
    for path, values in parameters.items():
        if not isinstance(path, str) or not path.strip():
            raise ConfigValidationError("Sweep parameter paths must be non-empty strings")
        if not isinstance(values, list) or not values:
            raise ConfigValidationError(
                "Sweep parameter {} must have a non-empty value list".format(path)
            )
    return config
