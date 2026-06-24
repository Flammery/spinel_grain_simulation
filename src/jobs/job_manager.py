"""Abaqus data-check and Explicit solver lifecycle management."""

import json
import os
import shutil

from abaqus import mdb
from abaqusConstants import ANALYSIS, DOUBLE, FULL, SINGLE


def _read_json(path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def _write_json(path, value):
    with path.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def _new_input_job(name, input_path, job_config):
    precision = DOUBLE if job_config["explicit_precision"] == "double" else SINGLE
    nodal = FULL if job_config["nodal_output_precision"] == "full" else SINGLE
    return mdb.JobFromInputFile(
        name=name, inputFileName=str(input_path), type=ANALYSIS,
        explicitPrecision=precision, nodalOutputPrecision=nodal,
        numCpus=int(job_config["cpus"]), numDomains=int(job_config["cpus"]),
    )


def _completed_from_files(logs, job_name):
    log_path = logs / (job_name + ".log")
    sta_path = logs / (job_name + ".sta")
    if not log_path.is_file() or not sta_path.is_file():
        return False
    log_text = log_path.read_text(encoding="utf-8", errors="ignore").upper()
    sta_text = sta_path.read_text(encoding="utf-8", errors="ignore").upper()
    return (
        "ABAQUS JOB {} COMPLETED".format(job_name.upper()) in log_text
        and "THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in sta_text
    )


def _observed_status(job, logs, job_name):
    api_status = str(job.status) if job.status is not None else None
    if api_status in {"COMPLETED", "CHECK_COMPLETED"}:
        return api_status, "abaqus_api"
    if _completed_from_files(logs, job_name):
        return "COMPLETED", "log_and_sta"
    return api_status or "UNKNOWN", "abaqus_api_and_files"


def run_jobs(artifacts, config):
    """Run data check first, then the smallest configured Explicit analysis."""
    manifest = _read_json(artifacts["manifest"])
    input_path = artifacts["root"] / manifest["artifacts"]["input"]
    logs = artifacts["logs"]
    original = os.getcwd()
    statuses = {}
    try:
        os.chdir(str(logs))
        data_check_name = manifest["job_name"] + "_datacheck"
        if _completed_from_files(logs, data_check_name):
            statuses["data_check"] = "COMPLETED"
            statuses["data_check_source"] = "existing_log_and_sta"
        else:
            data_check = _new_input_job(data_check_name, input_path, config["job"])
            data_check.submit(datacheckJob=True)
            data_check.waitForCompletion()
            statuses["data_check"], statuses["data_check_source"] = _observed_status(
                data_check, logs, data_check_name
            )
        manifest["data_check_status"] = statuses["data_check"]
        manifest["data_check_status_source"] = statuses["data_check_source"]
        _write_json(artifacts["manifest"], manifest)
        if statuses["data_check"] not in {"COMPLETED", "CHECK_COMPLETED"}:
            raise RuntimeError("Abaqus data check did not complete: {}".format(statuses["data_check"]))

        existing_odb = artifacts["odb"] / (manifest["job_name"] + ".odb")
        if _completed_from_files(logs, manifest["job_name"]) and existing_odb.is_file():
            statuses["solver"] = "COMPLETED"
            statuses["solver_source"] = "existing_log_sta_and_odb"
            manifest["solver_status"] = statuses["solver"]
            manifest["solver_status_source"] = statuses["solver_source"]
            _write_json(artifacts["manifest"], manifest)
            return {"statuses": statuses, "odb": existing_odb}
        analysis = _new_input_job(manifest["job_name"], input_path, config["job"])
        analysis.submit()
        analysis.waitForCompletion()
        statuses["solver"], statuses["solver_source"] = _observed_status(
            analysis, logs, manifest["job_name"]
        )
        manifest["solver_status"] = statuses["solver"]
        manifest["solver_status_source"] = statuses["solver_source"]
        _write_json(artifacts["manifest"], manifest)
        if statuses["solver"] != "COMPLETED":
            raise RuntimeError("Abaqus Explicit job did not complete: {}".format(statuses["solver"]))
        source_odb = logs / (manifest["job_name"] + ".odb")
        destination_odb = artifacts["odb"] / source_odb.name
        if not source_odb.is_file():
            raise RuntimeError("Completed job did not create an ODB")
        if destination_odb.exists():
            raise RuntimeError("Refusing to overwrite existing ODB: {}".format(destination_odb))
        shutil.move(str(source_odb), str(destination_odb))
        manifest["artifacts"]["odb"] = str(destination_odb.relative_to(artifacts["root"]))
        _write_json(artifacts["manifest"], manifest)
        return {"statuses": statuses, "odb": destination_odb}
    finally:
        os.chdir(original)
