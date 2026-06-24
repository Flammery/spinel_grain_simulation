"""Thin Abaqus/CAE noGUI entry point for building one configured model."""

import sys
from pathlib import Path


ROOT = Path.cwd().resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.abaqus_model.model_builder import build_model


def _arguments(argv):
    values = [value for value in argv if str(value).lower().endswith(".json")]
    if len(values) > 1:
        raise SystemExit("Only one case configuration may be supplied")
    if values:
        return values[0]
    return str(ROOT / "configs" / "baseline_elastic_continuous_2d.json")


result = build_model(_arguments(sys.argv), ROOT)
print("BUILD_COMPLETED case={} job={}".format(
    result["manifest"]["case_name"], result["manifest"]["job_name"]
))
sys.stdout.flush()
