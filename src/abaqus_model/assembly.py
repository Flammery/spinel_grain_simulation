"""Assembly and rigid-body coupling for the indentation model."""

from abaqusConstants import CARTESIAN, ON

from src.common.validation import abrasive_center_positions
from .geometry import ABRASIVE, ABRASIVE_RP, ABRASIVE_SURFACE, WORKPIECE


WORKPIECE_INSTANCE = "WORKPIECE-1"
ABRASIVE_INSTANCE = "ABRASIVE-1"


def create_assembly(model, config):
    assembly = model.rootAssembly
    assembly.DatumCsysByDefault(CARTESIAN)
    workpiece = assembly.Instance(name=WORKPIECE_INSTANCE, part=model.parts[WORKPIECE], dependent=ON)
    abrasive = assembly.Instance(name=ABRASIVE_INSTANCE, part=model.parts[ABRASIVE], dependent=ON)
    positions = abrasive_center_positions(config)
    assembly.translate(
        instanceList=(ABRASIVE_INSTANCE,),
        vector=(float(config["geometry"]["abrasive"]["initial_x_um"]), positions["initial_y_um"], 0.0),
    )
    # Analytical rigid parts are intrinsically coupled to their part reference
    # point; no deformable-body RigidBody constraint is created.
    assembly.regenerate()
    return assembly, workpiece, abrasive
