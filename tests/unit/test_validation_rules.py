"""Unit coverage for schema-v2 geometry, physics-scope, and output rules."""

import unittest
from copy import deepcopy
from pathlib import Path

from src.common.config_loader import load_case_bundle, load_json
from src.common.validation import (
    ConfigValidationError,
    abrasive_center_positions,
    validate_case_config,
    validate_orientations_config,
)


ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "configs" / "baseline_elastic_continuous_2d.json"


class ValidationRuleTests(unittest.TestCase):
    def setUp(self):
        self.config = load_json(BASELINE)

    def assert_rejected(self, pattern, mutate):
        candidate = deepcopy(self.config)
        mutate(candidate)
        with self.assertRaisesRegex(ConfigValidationError, pattern):
            validate_case_config(candidate)

    def test_complete_unit_system_is_required(self):
        self.assert_rejected("units.density", lambda c: c["units"].pop("density"))

    def test_case_parameter_status_is_validated(self):
        self.assert_rejected("parameter_status", lambda c: c["case"].update(parameter_status="unknown"))

    def test_positive_initial_clearance_is_required(self):
        self.assert_rejected("initial_clearance", lambda c: c["geometry"]["abrasive"].update(initial_clearance_um=0.0))

    def test_normal_behavior_is_hard(self):
        self.assert_rejected("normal_behavior", lambda c: c["contact"].update(normal_behavior="soft"))

    def test_amplitude_is_smooth_step(self):
        self.assert_rejected("amplitude", lambda c: c["loading"].update(amplitude="ramp"))

    def test_element_type_is_cpe4r(self):
        self.assert_rejected("element_type", lambda c: c["mesh"].update(element_type="CPE3"))

    def test_job_precision_is_validated(self):
        self.assert_rejected("explicit_precision", lambda c: c["job"].update(explicit_precision="quad"))
        self.assert_rejected("nodal_output_precision", lambda c: c["job"].update(nodal_output_precision="double"))

    def test_output_entries_must_be_strings(self):
        self.assert_rejected("entries", lambda c: c["output"]["field"].update(variables=["S", 3]))

    def test_duplicate_output_entries_are_rejected(self):
        self.assert_rejected("duplicate", lambda c: c["output"]["global_history"].update(variables=["ALLIE", "ALLIE", "ALLKE", "ALLAE", "ETOTAL"]))

    def test_unsupported_output_variable_is_rejected(self):
        self.assert_rejected("unsupported", lambda c: c["output"]["field"].update(variables=["S", "BOGUS"]))

    def test_center_position_formulas_and_values(self):
        values = abrasive_center_positions(self.config)
        self.assertAlmostEqual(values["initial_y_um"], 10.05)
        self.assertAlmostEqual(values["final_y_um"], 9.9)
        self.assertAlmostEqual(values["u2_um"], -0.15)
        self.assert_rejected("Initial centre formula", lambda c: c["geometry"]["abrasive"].update(initial_center_formula="radius"))

    def test_inclined_boundary_must_cross_full_height(self):
        self.assert_rejected("completely through", lambda c: c["geometry"]["grain_boundary"].update(angle_deg=60.0))

    def test_scratch_trajectory_must_cross_boundary(self):
        template = load_json(ROOT / "configs" / "bicrystal_anisotropic_2d.json")
        template["loading"]["scratch_distance_um"] = 5.0
        template["loading"]["scratch_duration_us"] = 25.0
        with self.assertRaisesRegex(ConfigValidationError, "must cross"):
            validate_case_config(template)

    def test_nominal_thickness_only_applies_to_solid_cohesive(self):
        self.assert_rejected("nominal_thickness", lambda c: c["geometry"]["grain_boundary"].update(nominal_thickness_um=0.1))

    def test_future_templates_load_but_are_disabled(self):
        for name in ("bicrystal_anisotropic_2d.json", "bicrystal_cohesive_2d.json"):
            bundle = load_case_bundle(ROOT / "configs" / name, ROOT)
            self.assertFalse(bundle["case_config"]["enabled"])

    def test_baseline_scope_has_no_future_features(self):
        validate_case_config(self.config)
        self.assertTrue(self.config["enabled"])
        self.assertFalse(any(self.config["features"].values()))
        self.assertEqual(self.config["material"]["assignment"]["grain_a"], self.config["material"]["assignment"]["grain_b"])

    def test_bunge_ranges_are_independent(self):
        orientations = load_json(ROOT / "configs" / "orientations.json")
        orientations["orientation_sets"]["same_orientation_control"]["grain_a"][1] = 181.0
        with self.assertRaisesRegex(ConfigValidationError, r"\[0, 180\]"):
            validate_orientations_config(orientations)

    def test_orientation_set_requires_both_grains(self):
        orientations = load_json(ROOT / "configs" / "orientations.json")
        del orientations["orientation_sets"]["same_orientation_control"]["grain_b"]
        with self.assertRaisesRegex(ConfigValidationError, "grain_a and grain_b"):
            validate_orientations_config(orientations)

    def test_ebsd_module_filename_is_lowercase(self):
        names = [path.name for path in (ROOT / "src" / "microstructure").iterdir()]
        self.assertIn("ebsd_import.py", names)
        self.assertNotIn("ebSD_import.py", names)


if __name__ == "__main__":
    unittest.main()
