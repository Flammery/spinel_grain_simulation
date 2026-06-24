"""Abaqus isotropic elastic material construction."""


def create_isotropic_material(model, name, definition):
    """Create the provisional density + isotropic elasticity definition."""
    elastic = definition["elastic"]
    if elastic["type"] != "isotropic":
        raise ValueError("Milestone 2 requires an isotropic elastic material")
    material = model.Material(name=name)
    material.Density(table=((float(definition["density_mass_per_um3"]),),))
    material.Elastic(table=((
        float(elastic["youngs_modulus_mpa"]),
        float(elastic["poisson_ratio"]),
    ),))
    return material
