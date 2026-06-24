# Continuous elastic bicrystal indentation baseline

The Milestone 2 baseline is a 20 × 8 μm plane-strain workpiece built as one deformable Part. A vertical Partition at x = 10 μm creates Grain A and Grain B. The boundary has shared nodes and perfect displacement continuity. Both faces receive the same provisional isotropic material (`E = 250000 MPa`, `ν = 0.26`, density `0.00358` in project units) through one Section. No orientation or grain-boundary interaction is created.

The abrasive is an analytical rigid circular lower profile of radius 2 μm. Abaqus requires 2D analytical arcs smaller than 180°, so the same semicircle is represented by two tangent 90° arcs. Its initial center is

`y_center_initial = surface_y + radius + clearance = 10.05 μm`,

and its final center is

`y_center_final = surface_y + radius - indentation_depth = 9.9 μm`.

The prescribed RP displacement is therefore `U2 = -0.15 μm`; `U1 = UR3 = 0`. The bottom edge has U2 = 0, a single bottom-left vertex has U1 = 0, and both side edges remain free. One 0.2 μs Explicit `Indentation` Step uses a smooth-step amplitude. There is no horizontal motion.

The workpiece uses CPE4R with 0.5 μm global seeding and 0.2 μm refinement along the top/contact edge and grain boundary. General contact uses hard normal behavior and zero friction. Requested outputs are field S/LE/U/V/A plus contact output, global ALLIE/ALLKE/ALLAE/ALLFD/ALLDMD/ALLWK/ETOTAL, and abrasive RP RF2/U2.

The validated case `baseline-elastic-continuous-2d-6e3a429cb6` contains 1610 elements and 1704 workpiece mesh nodes. These are numerical placeholders and do not establish physical MgAl2O4 indentation behavior or material removal.
