"""Canonical ODB verification and scalar extraction boundary."""

import math

from odbAccess import openOdb


REQUIRED_ENERGIES = ("ALLIE", "ALLKE", "ALLAE", "ALLFD", "ALLDMD", "ETOTAL")
REQUIRED_RP = ("RF2", "U2")


def _find_histories(step):
    found = {}
    regions = {}
    for region_name, region in step.historyRegions.items():
        for variable_name, output in region.historyOutputs.items():
            if variable_name not in found:
                found[variable_name] = [(float(time), float(value)) for time, value in output.data]
                regions[variable_name] = region_name
    return found, regions


def _max_abs(series):
    return max(abs(value) for _, value in series) if series else 0.0


def inspect_odb(odb_path, expected_step, expected_u2, initial_y, expected_final_y):
    """Open an ODB, verify required histories, and calculate energy ratios."""
    odb = openOdb(path=str(odb_path), readOnly=True)
    try:
        if expected_step not in odb.steps:
            raise RuntimeError("ODB is missing step {}".format(expected_step))
        step = odb.steps[expected_step]
        if not step.frames:
            raise RuntimeError("ODB step has no frames")
        histories, regions = _find_histories(step)
        missing = [name for name in REQUIRED_ENERGIES + REQUIRED_RP if name not in histories]
        if missing:
            raise RuntimeError("ODB is missing required histories: {}".format(missing))
        final_u2 = histories["U2"][-1][1]
        final_center = initial_y + final_u2
        displacement_ok = math.isclose(final_u2, expected_u2, rel_tol=1e-5, abs_tol=1e-6)
        final_center_ok = math.isclose(final_center, expected_final_y, rel_tol=1e-5, abs_tol=1e-6)
        max_ie = _max_abs(histories["ALLIE"])
        max_ke = _max_abs(histories["ALLKE"])
        max_ae = _max_abs(histories["ALLAE"])
        max_fd = _max_abs(histories["ALLFD"])
        max_dmd = _max_abs(histories["ALLDMD"])
        max_total = _max_abs(histories["ETOTAL"])
        max_rf2 = _max_abs(histories["RF2"])
        kinetic_ratio = None if max_ie == 0.0 else max_ke / max_ie
        artificial_ratio = None if max_ie == 0.0 else max_ae / max_ie
        return {
            "odb_opened": True,
            "step": expected_step,
            "frame_count": len(step.frames),
            "history_regions": regions,
            "required_energy_histories_present": True,
            "required_rp_histories_present": True,
            "final_u2_um": final_u2,
            "expected_u2_um": expected_u2,
            "final_center_y_um": final_center,
            "expected_final_center_y_um": expected_final_y,
            "final_displacement_check": displacement_ok and final_center_ok,
            "max_allie_uN_um": max_ie,
            "max_allke_uN_um": max_ke,
            "max_allae_uN_um": max_ae,
            "max_allfd_uN_um": max_fd,
            "max_alldmd_uN_um": max_dmd,
            "max_abs_etotal_uN_um": max_total,
            "max_abs_rf2_uN": max_rf2,
            "final_rf2_uN": histories["RF2"][-1][1],
            "contact_force_nonzero_check": max_rf2 > 0.0,
            "max_kinetic_to_internal_ratio": kinetic_ratio,
            "max_artificial_to_internal_ratio": artificial_ratio,
            "quasi_static_energy_check_5_percent": kinetic_ratio is not None and kinetic_ratio <= 0.05,
            "artificial_energy_check_5_percent": artificial_ratio is not None and artificial_ratio <= 0.05,
            "field_output_keys_last_frame": sorted(step.frames[-1].fieldOutputs.keys()),
        }
    finally:
        odb.close()
