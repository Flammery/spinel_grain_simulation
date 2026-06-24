"""Abaqus/Explicit general contact for the rigid abrasive."""

from abaqusConstants import DEFAULT, FRICTIONLESS, GLOBAL, HARD, ON, PENALTY, SELF

from .steps import STEP_NAME


PROPERTY_NAME = "ABRASIVE_CONTACT_PROPERTY"
CONTACT_NAME = "ABRASIVE_GENERAL_CONTACT"


def create_contact(model, config):
    coefficient = float(config["contact"]["friction_coefficient"])
    prop = model.ContactProperty(PROPERTY_NAME)
    prop.NormalBehavior(
        pressureOverclosure=HARD, allowSeparation=ON,
        constraintEnforcementMethod=DEFAULT,
    )
    if coefficient == 0.0:
        prop.TangentialBehavior(formulation=FRICTIONLESS)
    else:
        prop.TangentialBehavior(formulation=PENALTY, table=((coefficient,),))
    interaction = model.ContactExp(name=CONTACT_NAME, createStepName=STEP_NAME)
    interaction.includedPairs.setValuesInStep(stepName=STEP_NAME, useAllstar=ON)
    interaction.contactPropertyAssignments.appendInStep(
        stepName=STEP_NAME, assignments=((GLOBAL, SELF, PROPERTY_NAME),)
    )
    return interaction
