"""Abaqus-independent bicrystal geometry data."""

from src.common.validation import grain_boundary_x_at_surface


def region_points(config):
    """Return robust interior points for the two partition faces."""
    width = float(config["geometry"]["workpiece"]["width_um"])
    height = float(config["geometry"]["workpiece"]["height_um"])
    x_bottom = float(config["geometry"]["grain_boundary"]["x_at_bottom_um"])
    x_top = grain_boundary_x_at_surface(config)
    x_mid = 0.5 * (x_bottom + x_top)
    return {
        "grain_a": (0.5 * x_mid, 0.5 * height),
        "grain_b": (0.5 * (x_mid + width), 0.5 * height),
    }


def boundary_endpoints(config):
    """Return bottom/top endpoints of the through-thickness partition line."""
    height = float(config["geometry"]["workpiece"]["height_um"])
    return (
        (float(config["geometry"]["grain_boundary"]["x_at_bottom_um"]), 0.0),
        (grain_boundary_x_at_surface(config), height),
    )
