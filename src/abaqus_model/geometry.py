"""Abaqus geometry construction for the continuous 2D indentation model."""

import math

from abaqusConstants import ANALYTIC_RIGID_SURFACE, DEFORMABLE_BODY, TWO_D_PLANAR

from src.microstructure.bicrystal import boundary_endpoints, region_points


WORKPIECE = "WORKPIECE"
ABRASIVE = "ABRASIVE"
GRAIN_A = "GRAIN_A"
GRAIN_B = "GRAIN_B"
BOTTOM_EDGE = "BOTTOM_EDGE"
TOP_EDGE = "TOP_EDGE"
PIN_VERTEX = "PIN_VERTEX"
GRAIN_BOUNDARY = "GRAIN_BOUNDARY"
ABRASIVE_RP = "ABRASIVE_RP"
ABRASIVE_SURFACE = "ABRASIVE_SURFACE"


def create_workpiece(model, config):
    width = float(config["geometry"]["workpiece"]["width_um"])
    height = float(config["geometry"]["workpiece"]["height_um"])
    sketch = model.ConstrainedSketch(name="__workpiece_profile__", sheetSize=4.0 * width)
    sketch.rectangle(point1=(0.0, 0.0), point2=(width, height))
    part = model.Part(name=WORKPIECE, dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
    part.BaseShell(sketch=sketch)
    del model.sketches[sketch.name]

    endpoints = boundary_endpoints(config)
    partition = model.ConstrainedSketch(name="__grain_boundary__", sheetSize=4.0 * width)
    partition.Line(point1=endpoints[0], point2=endpoints[1])
    part.PartitionFaceBySketch(faces=part.faces[:], sketch=partition)
    del model.sketches[partition.name]

    points = region_points(config)
    grain_a = part.faces.findAt(((points["grain_a"][0], points["grain_a"][1], 0.0),))
    grain_b = part.faces.findAt(((points["grain_b"][0], points["grain_b"][1], 0.0),))
    part.Set(name=GRAIN_A, faces=grain_a)
    part.Set(name=GRAIN_B, faces=grain_b)

    tol = 1.0e-7 * max(width, height)
    bottom = part.edges.getByBoundingBox(xMin=-tol, xMax=width + tol, yMin=-tol, yMax=tol)
    top = part.edges.getByBoundingBox(xMin=-tol, xMax=width + tol, yMin=height - tol, yMax=height + tol)
    boundary_mid = (0.5 * (endpoints[0][0] + endpoints[1][0]), 0.5 * height, 0.0)
    boundary = part.edges.findAt((boundary_mid,))
    pin = part.vertices.findAt(((0.0, 0.0, 0.0),))
    part.Set(name=BOTTOM_EDGE, edges=bottom)
    part.Set(name=TOP_EDGE, edges=top)
    part.Set(name=GRAIN_BOUNDARY, edges=boundary)
    part.Set(name=PIN_VERTEX, vertices=pin)
    part.Surface(name=TOP_EDGE, side1Edges=top)
    return part


def create_abrasive(model, config):
    radius = float(config["geometry"]["abrasive"]["radius_um"])
    sketch = model.ConstrainedSketch(name="__abrasive_profile__", sheetSize=6.0 * radius)
    diagonal = radius / math.sqrt(2.0)
    sketch.Arc3Points(
        point1=(-radius, 0.0), point2=(0.0, -radius),
        point3=(-diagonal, -diagonal),
    )
    sketch.Arc3Points(
        point1=(0.0, -radius), point2=(radius, 0.0),
        point3=(diagonal, -diagonal),
    )
    part = model.Part(name=ABRASIVE, dimensionality=TWO_D_PLANAR, type=ANALYTIC_RIGID_SURFACE)
    part.AnalyticRigidSurf2DPlanar(sketch=sketch)
    del model.sketches[sketch.name]
    reference = part.ReferencePoint(point=(0.0, 0.0, 0.0))
    part.Set(name=ABRASIVE_RP, referencePoints=(part.referencePoints[reference.id],))
    part.Surface(name=ABRASIVE_SURFACE, side2Edges=part.edges[:])
    return part
