"""Single Explicit indentation step."""

from abaqusConstants import ON, STEP


STEP_NAME = "Indentation"
AMPLITUDE_NAME = "INDENTATION_AMPLITUDE"


def create_indentation_step(model, config):
    duration = float(config["loading"]["indentation_duration_us"])
    model.ExplicitDynamicsStep(
        name=STEP_NAME, previous="Initial", timePeriod=duration, improvedDtMethod=ON
    )
    model.SmoothStepAmplitude(
        name=AMPLITUDE_NAME, timeSpan=STEP, data=((0.0, 0.0), (duration, 1.0))
    )
    return model.steps[STEP_NAME]
