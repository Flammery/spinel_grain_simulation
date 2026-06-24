"""CPE4R meshing with contact and grain-boundary refinement."""

import mesh
from abaqusConstants import CPE4R, EXPLICIT, QUAD, STRUCTURED

from .geometry import GRAIN_BOUNDARY, TOP_EDGE


def mesh_workpiece(part, config):
    mesh_config = config["mesh"]
    part.setMeshControls(regions=part.faces[:], elemShape=QUAD, technique=STRUCTURED)
    part.seedPart(
        size=float(mesh_config["global_size_um"]),
        deviationFactor=float(mesh_config["deviation_factor"]),
        minSizeFactor=float(mesh_config["min_size_factor"]),
    )
    part.seedEdgeBySize(
        edges=part.sets[TOP_EDGE].edges,
        size=float(mesh_config["contact_size_um"]),
        deviationFactor=float(mesh_config["deviation_factor"]),
        minSizeFactor=float(mesh_config["min_size_factor"]),
    )
    part.seedEdgeBySize(
        edges=part.sets[GRAIN_BOUNDARY].edges,
        size=float(mesh_config["grain_boundary_size_um"]),
        deviationFactor=float(mesh_config["deviation_factor"]),
        minSizeFactor=float(mesh_config["min_size_factor"]),
    )
    element = mesh.ElemType(elemCode=CPE4R, elemLibrary=EXPLICIT)
    part.setElementType(regions=(part.faces[:],), elemTypes=(element,))
    part.generateMesh()
    return {"nodes": len(part.nodes), "elements": len(part.elements)}
