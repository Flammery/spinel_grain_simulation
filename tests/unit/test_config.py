"""Tests for configuration loading, validation, naming, and paths."""

import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from src.common.config_loader import ConfigLoadError, load_case_bundle, load_json
from src.common.naming import build_case_name, canonical_json
from src.common.paths import ProjectPaths, find_project_root
from src.common.validation import (
    ConfigValidationError,
    validate_baseline_config,
    validate_parameter_sweep_config,
)


ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "configs" / "baseline_elastic_continuous_2d.json"


class ConfigTests(unittest.TestCase):
    """Exercise the portable Milestone 1 configuration boundary."""

    def test_baseline_bundle_loads(self):
        bundle = load_case_bundle(BASELINE, ROOT)
        self.assertEqual(bundle["case_config"]["model"]["name"], "ElasticContinuousIndentation2D")
        self.assertIn("spinel_isotropic_elastic", bundle["materials_config"]["materials"])
        self.assertNotIn("orientations_config", bundle)

    def test_case_name_is_deterministic(self):
        bundle = load_case_bundle(BASELINE, ROOT)
        self.assertEqual(build_case_name(bundle), build_case_name(deepcopy(bundle)))
        self.assertRegex(build_case_name(bundle), r"^baseline-elastic-continuous-2d-[0-9a-f]{10}$")

    def test_case_name_changes_with_configuration(self):
        bundle = load_case_bundle(BASELINE, ROOT)
        changed = deepcopy(bundle)
        changed["case_config"]["contact"]["friction_coefficient"] = 0.2
        self.assertNotEqual(build_case_name(bundle), build_case_name(changed))

    def test_canonical_json_ignores_mapping_order(self):
        self.assertEqual(canonical_json({"b": 2, "a": 1}), canonical_json({"a": 1, "b": 2}))

    def test_missing_file_has_clear_error(self):
        with self.assertRaisesRegex(ConfigLoadError, "does not exist"):
            load_json(ROOT / "configs" / "missing.json")

    def test_invalid_json_has_location(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text('{"broken":', encoding="utf-8")
            with self.assertRaisesRegex(ConfigLoadError, "line 1"):
                load_json(path)

    def test_invalid_friction_is_rejected(self):
        config = load_json(BASELINE)
        config["contact"]["friction_coefficient"] = -0.1
        with self.assertRaisesRegex(ConfigValidationError, "friction_coefficient"):
            validate_baseline_config(config)

    def test_reference_cannot_escape_project_root(self):
        config = load_json(BASELINE)
        config["references"]["materials"] = "../outside.json"
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as directory:
            path = Path(directory) / "case.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaisesRegex(ConfigLoadError, "escapes project root"):
                load_case_bundle(path, ROOT)

    def test_project_root_discovery(self):
        self.assertEqual(find_project_root(ROOT / "src" / "common"), ROOT)

    def test_parameter_sweep_template_is_valid_and_disabled(self):
        sweep = load_json(ROOT / "configs" / "parameter_sweep.json")
        validate_parameter_sweep_config(sweep)
        self.assertFalse(sweep["enabled"])

    def test_case_output_rejects_path_traversal(self):
        paths = ProjectPaths(ROOT)
        with self.assertRaisesRegex(ValueError, "one safe path segment"):
            paths.case_output("../collision")

    def test_case_output_creates_canonical_layout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "outputs").mkdir()
            paths = ProjectPaths(root)
            case = paths.case_output("case-a", create=True)
            self.assertEqual(
                {path.name for path in case.iterdir()},
                {"cae", "input", "logs", "odb", "figures", "tables", "reports"},
            )


if __name__ == "__main__":
    unittest.main()
