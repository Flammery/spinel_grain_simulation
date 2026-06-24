"""Minimal Abaqus/CAE noGUI smoke test used by the environment audit.

Run only through::

    abaqus cae noGUI=scripts/audit_abaqus_environment.py

This file deliberately imports Abaqus modules and therefore is not importable
from the ordinary Python test suite.
"""

import json
import os
import platform
import sys

from abaqus import mdb


MODEL_NAME = "EnvironmentAuditSmokeTest"


def main():
    """Create an in-memory model and print machine-readable audit facts."""
    if MODEL_NAME in mdb.models:
        del mdb.models[MODEL_NAME]
    mdb.Model(name=MODEL_NAME)
    result = {
        "model_created": MODEL_NAME in mdb.models,
        "model_name": MODEL_NAME,
        "platform": platform.platform(),
        "python_executable": sys.executable,
        "python_version": sys.version.replace("\n", " "),
    }
    payload = json.dumps(result, indent=2, sort_keys=True)
    output_path = os.path.join(os.getcwd(), "tmp", "abaqus_environment_smoke.json")
    with open(output_path, "w") as output_file:
        output_file.write(payload + "\n")
    print("ABAQUS_ENV_AUDIT=" + payload.replace("\n", " "))
    sys.stdout.flush()
    del mdb.models[MODEL_NAME]


if __name__ == "__main__":
    main()
