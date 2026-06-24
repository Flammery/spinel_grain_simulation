"""Canonical orchestration for the Milestone 2 Abaqus model."""

import json
import os
from datetime import datetime, timezone

from abaqus import mdb
from abaqusConstants import ANALYSIS, DOUBLE, FULL, OFF, PERCENTAGE, SINGLE

from src.common.config_loader import load_case_bundle
from src.common.naming import build_case_name, build_job_name, build_model_name
from src.common.paths import ProjectPaths
from src.common.validation import abrasive_center_positions
from src.materials.material_factory import SECTION_NAME, create_continuous_elastic_section

from .assembly import create_assembly
from .boundary_conditions import create_boundary_conditions
from .contact import create_contact
from .geometry import GRAIN_A, GRAIN_B, WORKPIECE, create_abrasive, create_workpiece
from .mesh import mesh_workpiece
from .outputs import create_output_requests
from .steps import create_indentation_step


def _write_json(path, value):
    with path.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def _assert_milestone_2_scope(config):
    if not config["enabled"]:
        raise ValueError("Disabled template cannot be built")
    forbidden = (
        "scratch_enabled", "orientation_enabled", "cohesive_enabled",
        "damage_enabled", "element_deletion_enabled",
    )
    active = [name for name in forbidden if config["features"][name]]
    if active:
        raise ValueError("Milestone 2 forbids active features: {}".format(active))
    if config["model"]["topology"] != "single_partitioned_part_shared_nodes":
        raise ValueError("Milestone 2 requires a single partitioned Part with shared nodes")


def build_model(config_path, project_root=None):
    """Build, audit, save CAE, and write INP without submitting a solver."""
    bundle = load_case_bundle(config_path, project_root)
    config = bundle["case_config"]
    _assert_milestone_2_scope(config)
    paths = ProjectPaths.discover(config_path) if project_root is None else ProjectPaths(project_root)
    case_name = build_case_name(bundle)
    case_root = paths.case_output(case_name, create=True)
    artifacts = paths.case_artifacts(case_name)
    model_name = build_model_name(bundle)
    job_name = build_job_name(bundle)
    _write_json(artifacts["resolved_config"], bundle)

    if model_name in mdb.models:
        del mdb.models[model_name]
    model = mdb.Model(name=model_name)
    workpiece = create_workpiece(model, config)
    create_abrasive(model, config)
    create_continuous_elastic_section(model, bundle)
    workpiece.SectionAssignment(region=workpiece.sets[GRAIN_A], sectionName=SECTION_NAME)
    workpiece.SectionAssignment(region=workpiece.sets[GRAIN_B], sectionName=SECTION_NAME)
    mesh_stats = mesh_workpiece(workpiece, config)
    create_assembly(model, config)
    create_indentation_step(model, config)
    create_boundary_conditions(model, config)
    create_contact(model, config)
    requested_outputs = create_output_requests(model, config)

    surface_count = sum(len(part.surfaces) for part in model.parts.values())
    set_count = sum(len(part.sets) for part in model.parts.values())
    audit = {
        "part_count": len(model.parts),
        "material_count": len(model.materials),
        "section_count": len(model.sections),
        "section_assignment_count": len(workpiece.sectionAssignments),
        "interaction_count": len(model.interactions),
        "grain_boundary_interaction_count": 0,
        "part_set_count": set_count,
        "part_surface_count": surface_count,
        "boundary_condition_count": len(model.boundaryConditions),
        "step_count_excluding_initial": len(model.steps) - 1,
    }
    expected = {
        "part_count": 2, "material_count": 1, "section_count": 1,
        "section_assignment_count": 2, "interaction_count": 1,
        "grain_boundary_interaction_count": 0,
        "part_set_count": 7, "part_surface_count": 2,
        "boundary_condition_count": 3, "step_count_excluding_initial": 1,
    }
    if audit != expected:
        raise RuntimeError("Model structure audit failed: actual={} expected={}".format(audit, expected))

    precision = DOUBLE if config["job"]["explicit_precision"] == "double" else SINGLE
    nodal_precision = FULL if config["job"]["nodal_output_precision"] == "full" else SINGLE
    job = mdb.Job(
        name=job_name, model=model_name, type=ANALYSIS,
        memory=int(config["job"]["memory_percent"]), memoryUnits=PERCENTAGE,
        explicitPrecision=precision, nodalOutputPrecision=nodal_precision,
        numCpus=int(config["job"]["cpus"]), numDomains=int(config["job"]["cpus"]),
    )
    cae_path = artifacts["cae"] / (case_name + ".cae")
    mdb.saveAs(pathName=str(cae_path))
    old_cwd = os.getcwd()
    try:
        os.chdir(str(artifacts["input"]))
        job.writeInput(consistencyChecking=OFF)
    finally:
        os.chdir(old_cwd)
    input_path = artifacts["input"] / (job_name + ".inp")
    if not cae_path.is_file() or not input_path.is_file():
        raise RuntimeError("CAE or INP artifact was not created")

    positions = abrasive_center_positions(config)
    manifest = {
        "schema_version": 1,
        "case_name": case_name,
        "model_name": model_name,
        "job_name": job_name,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "build_status": "COMPLETED",
        "solver_status": "NOT_RUN",
        "topology": config["model"]["topology"],
        "features": config["features"],
        "abrasive_center": positions,
        "mesh": mesh_stats,
        "model_audit": audit,
        "requested_outputs": requested_outputs,
        "artifacts": {
            "cae": str(cae_path.relative_to(case_root)),
            "input": str(input_path.relative_to(case_root)),
        },
    }
    _write_json(artifacts["manifest"], manifest)
    return {"bundle": bundle, "manifest": manifest, "artifacts": artifacts}
