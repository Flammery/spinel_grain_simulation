"""Pure-Python validation for versioned project configuration."""

import math


class ConfigValidationError(ValueError):
    """Raised when a configuration value is missing or inconsistent."""


PARAMETER_STATUSES = {
    "measured", "literature-derived", "calibrated", "estimated", "provisional"
}

UNIT_SYSTEM = {
    "length": "um",
    "force": "uN",
    "stress": "MPa",
    "time": "us",
    "mass": "uN_us2_per_um",
    "density": "uN_us2_per_um4",
    "energy": "uN_um",
    "surface_energy": "uN_per_um",
    "velocity": "um_per_us",
    "cohesive_stiffness": "MPa_per_um",
}

OUTPUT_VARIABLES = {
    "field": {"S", "LE", "U", "V", "A", "PE", "PEEQ", "STATUS"},
    "contact_field": {"CSTRESS", "CDISP", "CFORCE"},
    "global_history": {
        "ALLIE", "ALLKE", "ALLAE", "ALLFD", "ALLWK", "ALLVD", "ALLCD",
        "ALLDMD", "ETOTAL",
    },
    "abrasive_reference_history": {"RF1", "RF2", "U1", "U2", "V1", "V2"},
    "grain_boundary": {"CSDMG", "CSMAXSCRT", "CSQUADSCRT", "CSTRESS", "CDISP"},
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
            raise ConfigValidationError("{} must be {} {}".format(dotted_path, operator, minimum))
    if maximum is not None and value > maximum:
        raise ConfigValidationError("{} must be <= {}".format(dotted_path, maximum))
    return value


def _integer(config, dotted_path, minimum=None):
    value = _value(config, dotted_path)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigValidationError("{} must be an integer".format(dotted_path))
    if minimum is not None and value < minimum:
        raise ConfigValidationError("{} must be >= {}".format(dotted_path, minimum))
    return value


def _text(config, dotted_path):
    value = _value(config, dotted_path)
    if not isinstance(value, str) or not value.strip():
        raise ConfigValidationError("{} must be a non-empty string".format(dotted_path))
    return value


def _boolean(config, dotted_path):
    value = _value(config, dotted_path)
    if not isinstance(value, bool):
        raise ConfigValidationError("{} must be a boolean".format(dotted_path))
    return value


def _variables(config, group, allow_empty=False):
    path = "output.{}.variables".format(group)
    values = _value(config, path)
    if not isinstance(values, list) or (not values and not allow_empty):
        raise ConfigValidationError("{} must be {}list".format(path, "a non-empty " if not allow_empty else "a "))
    if any(not isinstance(value, str) or not value for value in values):
        raise ConfigValidationError("{} entries must be non-empty strings".format(path))
    if len(values) != len(set(values)):
        raise ConfigValidationError("{} contains duplicate output variables".format(path))
    unsupported = sorted(set(values) - OUTPUT_VARIABLES[group])
    if unsupported:
        raise ConfigValidationError("{} contains unsupported variables: {}".format(path, unsupported))
    return values


def grain_boundary_x_at_surface(config):
    """Return the x coordinate where the configured boundary meets the top surface."""
    bottom_x = float(_value(config, "geometry.grain_boundary.x_at_bottom_um"))
    height = float(_value(config, "geometry.workpiece.height_um"))
    angle = math.radians(float(_value(config, "geometry.grain_boundary.angle_deg")))
    return bottom_x + height * math.tan(angle)


def abrasive_center_positions(config):
    """Return initial/final abrasive centre y and total prescribed U2."""
    surface = float(_value(config, "geometry.workpiece.surface_y_um"))
    radius = float(_value(config, "geometry.abrasive.radius_um"))
    clearance = float(_value(config, "geometry.abrasive.initial_clearance_um"))
    depth = float(_value(config, "loading.indentation_depth_um"))
    initial = surface + radius + clearance
    final = surface + radius - depth
    return {"initial_y_um": initial, "final_y_um": final, "u2_um": final - initial}


def validate_case_config(config):
    """Validate a schema-v2 executable case or disabled future template."""
    if not isinstance(config, dict):
        raise ConfigValidationError("Case configuration must be a JSON object")
    if _integer(config, "schema_version", minimum=1) != 2:
        raise ConfigValidationError("Only case schema_version 2 is supported")
    _boolean(config, "enabled")
    _text(config, "case.name")
    _integer(config, "case.random_seed", minimum=0)
    if _text(config, "case.parameter_status") not in PARAMETER_STATUSES:
        raise ConfigValidationError("case.parameter_status must be one of {}".format(sorted(PARAMETER_STATUSES)))

    for key, expected in UNIT_SYSTEM.items():
        actual = _text(config, "units." + key)
        if actual != expected:
            raise ConfigValidationError("units.{} must be {!r}, got {!r}".format(key, expected, actual))

    if _text(config, "model.analysis") != "explicit":
        raise ConfigValidationError("model.analysis must be 'explicit'")
    if _text(config, "model.kinematics") != "plane_strain":
        raise ConfigValidationError("model.kinematics must be 'plane_strain'")
    topology = _text(config, "model.topology")

    scratch = _boolean(config, "features.scratch_enabled")
    orientation = _boolean(config, "features.orientation_enabled")
    cohesive = _boolean(config, "features.cohesive_enabled")
    damage = _boolean(config, "features.damage_enabled")
    deletion = _boolean(config, "features.element_deletion_enabled")
    if cohesive and topology == "single_partitioned_part_shared_nodes":
        raise ConfigValidationError("cohesive requires separable grain surfaces or a seam")
    if damage and not cohesive:
        raise ConfigValidationError("grain-boundary damage requires cohesive_enabled")
    if deletion and not damage:
        raise ConfigValidationError("element deletion requires damage_enabled")

    width = _number(config, "geometry.workpiece.width_um", minimum=0, strict_min=True)
    height = _number(config, "geometry.workpiece.height_um", minimum=0, strict_min=True)
    surface = _number(config, "geometry.workpiece.surface_y_um", minimum=0, strict_min=True)
    if not math.isclose(surface, height, rel_tol=0.0, abs_tol=1e-12):
        raise ConfigValidationError("geometry.workpiece.surface_y_um must equal height_um")
    if _integer(config, "geometry.grain_count", minimum=1) != 2:
        raise ConfigValidationError("The bicrystal case requires grain_count = 2")
    bottom_x = _number(config, "geometry.grain_boundary.x_at_bottom_um", minimum=0)
    _number(config, "geometry.grain_boundary.angle_deg", minimum=-75, maximum=75)
    if _text(config, "geometry.grain_boundary.angle_reference") != "from_vertical":
        raise ConfigValidationError("grain-boundary angle_reference must be 'from_vertical'")
    top_x = grain_boundary_x_at_surface(config)
    if not (0.0 < bottom_x < width and 0.0 < top_x < width):
        raise ConfigValidationError("Inclined grain boundary must pass completely through the workpiece")
    boundary = _value(config, "geometry.grain_boundary")
    if "nominal_thickness_um" in boundary and boundary.get("formulation") != "solid_cohesive":
        raise ConfigValidationError("nominal_thickness_um applies only to solid_cohesive formulation")
    if boundary.get("formulation") == "solid_cohesive":
        _number(config, "geometry.grain_boundary.nominal_thickness_um", minimum=0, strict_min=True)

    if _text(config, "geometry.abrasive.type") != "analytical_rigid_circle":
        raise ConfigValidationError("geometry.abrasive.type must be 'analytical_rigid_circle'")
    radius = _number(config, "geometry.abrasive.radius_um", minimum=0, strict_min=True)
    start_x = _number(config, "geometry.abrasive.initial_x_um", minimum=0)
    clearance = _number(config, "geometry.abrasive.initial_clearance_um", minimum=0, strict_min=True)
    if start_x > width:
        raise ConfigValidationError("Abrasive initial_x_um must lie within the workpiece")
    if _text(config, "geometry.abrasive.initial_center_formula") != "surface_y + radius + clearance":
        raise ConfigValidationError("Initial centre formula must be surface_y + radius + clearance")
    if _text(config, "geometry.abrasive.final_center_formula") != "surface_y + radius - indentation_depth":
        raise ConfigValidationError("Final centre formula must be surface_y + radius - indentation_depth")
    positions = abrasive_center_positions(config)
    if positions["initial_y_um"] - radius <= surface:
        raise ConfigValidationError("Abrasive must have a positive initial gap and no initial penetration")

    depth = _number(config, "loading.indentation_depth_um", minimum=0, strict_min=True)
    duration = _number(config, "loading.indentation_duration_us", minimum=0, strict_min=True)
    if depth >= min(radius, height):
        raise ConfigValidationError("Indentation depth must be smaller than radius and workpiece height")
    if _text(config, "loading.amplitude") != "smooth_step":
        raise ConfigValidationError("loading.amplitude must be 'smooth_step'")
    if scratch:
        distance = _number(config, "loading.scratch_distance_um", minimum=0, strict_min=True)
        scratch_time = _number(config, "loading.scratch_duration_us", minimum=0, strict_min=True)
        velocity = _number(config, "loading.scratch_velocity_um_per_us", minimum=0, strict_min=True)
        end_x = start_x + distance
        if end_x > width:
            raise ConfigValidationError("Scratch path extends beyond workpiece width")
        if not start_x < top_x < end_x:
            raise ConfigValidationError("Scratch trajectory must cross the grain boundary")
        if not math.isclose(velocity, distance / scratch_time, rel_tol=1e-9, abs_tol=1e-12):
            raise ConfigValidationError("Scratch velocity must equal distance / duration")

    assignments = _value(config, "material.assignment")
    if not isinstance(assignments, dict) or set(assignments) != {"grain_a", "grain_b"}:
        raise ConfigValidationError("material.assignment must contain exactly grain_a and grain_b")
    selected_material = _text(config, "material.selection")
    for grain in ("grain_a", "grain_b"):
        if _text(config, "material.assignment." + grain) != selected_material:
            raise ConfigValidationError("Both grains must use material.selection in current templates")
    if orientation:
        _text(config, "orientation_selection")

    if _text(config, "contact.normal_behavior") != "hard":
        raise ConfigValidationError("contact.normal_behavior must be 'hard'")
    _number(config, "contact.friction_coefficient", minimum=0, maximum=2)
    global_size = _number(config, "mesh.global_size_um", minimum=0, strict_min=True)
    for key in ("contact_size_um", "grain_boundary_size_um"):
        size = _number(config, "mesh." + key, minimum=0, strict_min=True)
        if size > global_size:
            raise ConfigValidationError("mesh.{} must not exceed global_size_um".format(key))
    if _text(config, "mesh.element_type") != "CPE4R":
        raise ConfigValidationError("mesh.element_type must be 'CPE4R'")

    field_interval = _number(config, "output.field.interval_us", minimum=0, strict_min=True)
    history_interval = _number(config, "output.global_history.interval_us", minimum=0, strict_min=True)
    rp_interval = _number(config, "output.abrasive_reference_history.interval_us", minimum=0, strict_min=True)
    for path, interval in (("field", field_interval), ("global_history", history_interval), ("abrasive_reference_history", rp_interval)):
        if interval > duration:
            raise ConfigValidationError("output.{} interval exceeds indentation duration".format(path))
    _variables(config, "field")
    contact_enabled = _boolean(config, "output.contact_field.enabled")
    _variables(config, "contact_field", allow_empty=not contact_enabled)
    global_vars = _variables(config, "global_history")
    rp_vars = _variables(config, "abrasive_reference_history")
    gb_enabled = _boolean(config, "output.grain_boundary.enabled")
    _variables(config, "grain_boundary", allow_empty=not gb_enabled)
    for required in ("ALLIE", "ALLKE", "ALLAE", "ETOTAL"):
        if required not in global_vars:
            raise ConfigValidationError("output.global_history must include {}".format(required))
    for required in ("RF2", "U2"):
        if required not in rp_vars:
            raise ConfigValidationError("output.abrasive_reference_history must include {}".format(required))

    _integer(config, "job.cpus", minimum=1)
    _number(config, "job.memory_percent", minimum=1, maximum=100)
    _text(config, "job.name_prefix")
    if _text(config, "job.explicit_precision") not in {"single", "double"}:
        raise ConfigValidationError("job.explicit_precision must be single or double")
    if _text(config, "job.nodal_output_precision") not in {"single", "full"}:
        raise ConfigValidationError("job.nodal_output_precision must be single or full")
    refs = _value(config, "references")
    if not isinstance(refs, dict):
        raise ConfigValidationError("references must be an object")
    _text(config, "references.materials")
    if orientation:
        _text(config, "references.orientations")
    return config


validate_baseline_config = validate_case_config


def validate_materials_config(config):
    """Validate material and future cohesive parameter metadata."""
    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only materials schema_version 1 is supported")
    materials = _value(config, "materials")
    if not isinstance(materials, dict) or not materials:
        raise ConfigValidationError("materials must be a non-empty object")
    for name, material in materials.items():
        if material.get("status") not in PARAMETER_STATUSES:
            raise ConfigValidationError("materials.{}.status is invalid".format(name))
        if not isinstance(material.get("source_id"), str) or not material["source_id"]:
            raise ConfigValidationError("materials.{}.source_id is required".format(name))
        _number(config, "materials.{}.density_mass_per_um3".format(name), minimum=0, strict_min=True)
        elastic_type = _text(config, "materials.{}.elastic.type".format(name))
        if elastic_type == "isotropic":
            _number(config, "materials.{}.elastic.youngs_modulus_mpa".format(name), minimum=0, strict_min=True)
            _number(config, "materials.{}.elastic.poisson_ratio".format(name), minimum=-1.0, maximum=0.499)
        elif elastic_type == "cubic":
            base = "materials.{}.elastic.".format(name)
            c11 = _number(config, base + "c11_mpa", minimum=0, strict_min=True)
            c12 = _number(config, base + "c12_mpa")
            c44 = _number(config, base + "c44_mpa", minimum=0, strict_min=True)
            if not (c11 > abs(c12) and c11 + 2.0 * c12 > 0 and c44 > 0):
                raise ConfigValidationError("Cubic elastic constants violate stability conditions")
        else:
            raise ConfigValidationError("Unsupported elastic type: {}".format(elastic_type))
    interfaces = _value(config, "interfaces")
    for name, item in interfaces.items():
        if item.get("status") not in PARAMETER_STATUSES:
            raise ConfigValidationError("interfaces.{}.status is invalid".format(name))
    return config


def validate_orientations_config(config):
    """Validate Bunge ZXZ sets and their exact angular ranges."""
    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only orientations schema_version 1 is supported")
    if _text(config, "convention") != "Bunge ZXZ":
        raise ConfigValidationError("orientation convention must be Bunge ZXZ")
    sets = _value(config, "orientation_sets")
    if not isinstance(sets, dict) or not sets:
        raise ConfigValidationError("orientation_sets must be a non-empty object")
    maxima = (360.0, 180.0, 360.0)
    for set_name, grains in sets.items():
        if not isinstance(grains, dict) or not {"grain_a", "grain_b"}.issubset(grains):
            raise ConfigValidationError("orientation set {} must contain grain_a and grain_b".format(set_name))
        for grain_name in ("grain_a", "grain_b"):
            angles = grains[grain_name]
            if not isinstance(angles, list) or len(angles) != 3:
                raise ConfigValidationError("Orientation {}.{} must contain three Euler angles".format(set_name, grain_name))
            for index, (angle, maximum) in enumerate(zip(angles, maxima)):
                if isinstance(angle, bool) or not isinstance(angle, (int, float)) or not math.isfinite(float(angle)) or not 0 <= angle <= maximum:
                    raise ConfigValidationError("Bunge Euler angle {} must be in [0, {}]".format(index + 1, int(maximum)))
    return config


def validate_parameter_sweep_config(config):
    """Validate the disabled Cartesian sweep template structure."""
    if _integer(config, "schema_version", minimum=1) != 1:
        raise ConfigValidationError("Only sweep schema_version 1 is supported")
    _boolean(config, "enabled")
    _text(config, "base_config")
    if _text(config, "strategy") != "cartesian":
        raise ConfigValidationError("Only cartesian sweep strategy is supported")
    parameters = _value(config, "parameters")
    if not isinstance(parameters, dict) or not parameters:
        raise ConfigValidationError("parameters must be a non-empty object")
    for path, values in parameters.items():
        if not isinstance(path, str) or not path.strip() or not isinstance(values, list) or not values:
            raise ConfigValidationError("Sweep entries require a path and non-empty value list")
    return config
