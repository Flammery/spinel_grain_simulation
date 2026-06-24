# BicrystalScratch2D baseline definition

The planned baseline is a 2D plane-strain rectangular workpiece split into Grain A and Grain B by a configurable boundary. An analytical rigid circular abrasive first indents, then moves horizontally across the boundary.

The bottom boundary is fixed. Side constraints will be selected in Milestone 2 to remove rigid-body motion without suppressing valid lateral deformation. Contact will use hard normal behavior and configurable friction. Abaqus/Explicit is planned, subject to energy and rate verification.

Milestone 2 will begin with elastic grains and a no-damage cohesive interface. This isolates geometry, contact, meshing, output, and interface traction before damage initiation/evolution is introduced. Stress concentration is not classified as material removal.

All dimensions and process values come from `configs/baseline_2d.json`; material/interface values and orientation sets come from referenced JSON. The current values are provisional.

