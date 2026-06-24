"""Minimal constraints that retain free lateral workpiece deformation."""

from abaqusConstants import SET, UNSET

from src.common.validation import abrasive_center_positions
from .assembly import ABRASIVE_INSTANCE, WORKPIECE_INSTANCE
from .geometry import ABRASIVE_RP, BOTTOM_EDGE, PIN_VERTEX
from .steps import AMPLITUDE_NAME, STEP_NAME


def create_boundary_conditions(model, config):
    assembly = model.rootAssembly
    workpiece = assembly.instances[WORKPIECE_INSTANCE]
    abrasive = assembly.instances[ABRASIVE_INSTANCE]
    model.DisplacementBC(
        name="BOTTOM_U2", createStepName="Initial", region=workpiece.sets[BOTTOM_EDGE],
        u1=UNSET, u2=SET, ur3=UNSET,
    )
    model.DisplacementBC(
        name="PIN_U1", createStepName="Initial", region=workpiece.sets[PIN_VERTEX],
        u1=SET, u2=UNSET, ur3=UNSET,
    )
    rigid_bc = model.DisplacementBC(
        name="ABRASIVE_MOTION", createStepName="Initial", region=abrasive.sets[ABRASIVE_RP],
        u1=SET, u2=SET, ur3=SET,
    )
    rigid_bc.setValuesInStep(
        stepName=STEP_NAME,
        u2=abrasive_center_positions(config)["u2_um"],
        amplitude=AMPLITUDE_NAME,
    )
    return {"bottom": "BOTTOM_U2", "pin": "PIN_U1", "abrasive": "ABRASIVE_MOTION"}
