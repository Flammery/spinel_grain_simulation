"""Separate field, global-energy, rigid-RP, and grain-boundary outputs."""

import step

from .assembly import ABRASIVE_INSTANCE
from .geometry import ABRASIVE_RP
from .steps import STEP_NAME


def create_output_requests(model, config):
    output = config["output"]
    for name in tuple(model.fieldOutputRequests.keys()):
        del model.fieldOutputRequests[name]
    for name in tuple(model.historyOutputRequests.keys()):
        del model.historyOutputRequests[name]

    field_variables = list(output["field"]["variables"])
    if output["contact_field"]["enabled"]:
        field_variables.extend(output["contact_field"]["variables"])
    model.FieldOutputRequest(
        name="FIELD_OUTPUT", createStepName=STEP_NAME,
        variables=tuple(field_variables),
        timeInterval=float(output["field"]["interval_us"]),
    )
    model.HistoryOutputRequest(
        name="GLOBAL_ENERGY_HISTORY", createStepName=STEP_NAME,
        variables=tuple(output["global_history"]["variables"]),
        timeInterval=float(output["global_history"]["interval_us"]),
    )
    rp_region = model.rootAssembly.instances[ABRASIVE_INSTANCE].sets[ABRASIVE_RP]
    model.HistoryOutputRequest(
        name="ABRASIVE_RP_HISTORY", createStepName=STEP_NAME,
        variables=tuple(output["abrasive_reference_history"]["variables"]),
        region=rp_region,
        timeInterval=float(output["abrasive_reference_history"]["interval_us"]),
    )
    if output["grain_boundary"]["enabled"]:
        raise ValueError("Grain-boundary output is unavailable in the continuous Milestone 2 model")
    return {
        "field": tuple(field_variables),
        "global_history": tuple(output["global_history"]["variables"]),
        "abrasive_reference_history": tuple(output["abrasive_reference_history"]["variables"]),
        "grain_boundary": (),
    }
