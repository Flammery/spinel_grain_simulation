"""Run data check, Explicit solve, and ODB verification for the built baseline."""

import json
import sys
from pathlib import Path


ROOT = Path.cwd().resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.config_loader import load_case_bundle
from src.common.naming import build_case_name
from src.common.paths import ProjectPaths
from src.common.validation import abrasive_center_positions
from src.jobs.job_manager import run_jobs
from src.postprocess.odb_reader import inspect_odb
from src.abaqus_model.steps import STEP_NAME


def _write_json(path, value):
    with path.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


config_path = ROOT / "configs" / "baseline_elastic_continuous_2d.json"
bundle = load_case_bundle(config_path, ROOT)
case_name = build_case_name(bundle)
artifacts = ProjectPaths(ROOT).case_artifacts(case_name)
if not artifacts["manifest"].is_file():
    raise RuntimeError("Build the case before solver validation")
job_result = run_jobs(artifacts, bundle["case_config"])
positions = abrasive_center_positions(bundle["case_config"])
odb_result = inspect_odb(
    job_result["odb"], STEP_NAME, positions["u2_um"],
    positions["initial_y_um"], positions["final_y_um"],
)
log_text = ""
for path in artifacts["logs"].glob("*"):
    if path.is_file() and path.suffix.lower() in {".dat", ".msg", ".sta", ".log"}:
        try:
            log_text += path.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            pass
no_unresolved_overclosure = "no unresolved initial node-face overclosures found" in log_text
penetration_warning = not no_unresolved_overclosure and (
    "initial penetration" in log_text or "initial overclosure" in log_text
)
report = {
    "case_name": case_name,
    "data_check_status": job_result["statuses"]["data_check"],
    "solver_status": job_result["statuses"]["solver"],
    "positive_configured_clearance_um": bundle["case_config"]["geometry"]["abrasive"]["initial_clearance_um"],
    "initial_penetration_warning_found": penetration_warning,
    "no_unresolved_initial_overclosure_marker": no_unresolved_overclosure,
    "initial_penetration_check": no_unresolved_overclosure and not penetration_warning,
    "odb": odb_result,
}
_write_json(artifacts["reports"] / "validation.json", report)
manifest = json.loads(artifacts["manifest"].read_text(encoding="utf-8"))
manifest["validation"] = report
_write_json(artifacts["manifest"], manifest)
print("VALIDATION_COMPLETED case={} solver={}".format(case_name, report["solver_status"]))
sys.stdout.flush()
