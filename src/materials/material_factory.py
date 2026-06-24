"""Canonical Abaqus material and section factory."""

from .spinel_elastic import create_isotropic_material


MATERIAL_NAME = "SPINEL_ISOTROPIC_ELASTIC"
SECTION_NAME = "WORKPIECE_SECTION"


def create_continuous_elastic_section(model, bundle):
    """Create exactly one material and one solid section for both grains."""
    case = bundle["case_config"]
    selection = case["material"]["selection"]
    assignments = case["material"]["assignment"]
    if assignments["grain_a"] != selection or assignments["grain_b"] != selection:
        raise ValueError("Both grains must use the selected material")
    definition = bundle["materials_config"]["materials"][selection]
    create_isotropic_material(model, MATERIAL_NAME, definition)
    section = model.HomogeneousSolidSection(
        name=SECTION_NAME, material=MATERIAL_NAME, thickness=None
    )
    return section
