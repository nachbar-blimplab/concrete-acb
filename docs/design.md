# Concrete-block air curtain burner: design v0.3

Status: v0.3, 2026-12-06 (pinwheel corners; wall-top blowers with tapered slot ducts). Render: `render/index.html` (published as a private Claude artifact).

## Goal

An air curtain burner (ACB) whose firebox is stacked precast concrete blocks, modular in 4 ft lengths.

- Inside: 8 ft wide × 8 ft tall. Length in 4 ft steps; first build is an 8 ft cube.
- Walls: 2 ft thick, four courses of 2 ft high blocks.
- Air: one Canarm PW-12M blower and one 4 ft manifold per 4 ft of length, all on one long side.

## Blocks

All blocks are 2 × 2 ft in section.

| Block | Use | Weight (150 lb/ft³) |
|---|---|---|
| 2 × 2 × 6 ft | One per wall per course | 3,600 lb |
| 2 × 2 × 4 ft | One per end wall per course; long walls get one per course plus one per extra 4 ft module | 2,400 lb |

Only 4 ft and 6 ft blocks are used.

## Course pattern (pinwheel)

Confirmed by Dan 2026-12-06: every outside wall is 12 ft (for the 8 ft cube). Each course of each wall is one 4 ft block plus one 6 ft block (10 ft) and gains the last 2 ft from the perpendicular wall at one end.

Coordinates in feet: x along the length (outside 0 to X = L+4, inside 2 to L+2), z across (outside 0 to 12). Blower-side long wall is z 0–2, far long wall z 10–12, near end wall x 0–2, far end wall x L+2 to L+4. L = inside length.

| Wall | Odd courses (1, 3) | Even courses (2, 4) |
|---|---|---|
| Blower side (z 0–2) | x 0 to L+2 (laps near corner) | x 2 to L+4 (laps far corner) |
| Far end (x L+2 to L+4) | z 0–10 (laps blower-side corner) | z 2–12 (laps far-side corner) |
| Far side (z 10–12) | x 2 to L+4 (laps far corner) | x 0 to L+2 (laps near corner) |
| Near end (x 0–2) | z 2–12 (laps far-side corner) | z 0–10 (laps blower-side corner) |

- Every 6 ft block sits at a corner, the same corner of its wall in every course, arranged consistently around the pinwheel (Dan, 2026-12-07): at the near-corner end of the blower-side wall (x 0–6 odd, 2–8 even), the blower-side end of the far end wall (z 0–6 / 2–8), the far-corner end of the far side (x L–L+4 / L-2–L+2), and the far-side end of the near end wall (z 6–12 / 4–10). It laps through its corner in one course and butts against the crossing wall in the next, as the pinwheel reverses.
- The walls shift 2 ft between courses, so the 6/4 joint moves 2 ft too. For example, the blower-side wall has its 6/4 joint at x = 6 ft on odd courses and at x = 8 ft on even courses. No vertical joint lines up with one in the course above or below, and each corner alternates which wall runs through it.
- Longer units: each 4 ft module adds one 4 ft block per long wall per course. End walls stay 6 + 4.
- A script check confirmed no overlaps, no gaps and no aligned joints for L = 8 to 32 ft.

## Block schedule

| Inside length | 4 ft | 6 ft | Total blocks | Weight |
|---|---|---|---|---|
| 8 ft (first build) | 16 | 16 | 32 | 48.0 tons |
| 12 ft | 24 | 16 | 40 | 57.6 tons |
| 16 ft | 32 | 16 | 48 | 67.2 tons |
| 24 ft | 48 | 16 | 64 | 86.4 tons |
| 32 ft | 64 | 16 | 80 | 105.6 tons |
| +4 ft | +8 | — | +8 | +9.6 tons |

Outside footprint: 12 ft × (L + 4) ft. The 8 ft build is 12 × 12 ft; the 32 ft unit is 12 × 36 ft with 8 blowers, 8 ducts and 8 brackets.

## Air system

Canarm PW-12M direct-drive pressure blower (from the Canarm PW Series literature):

- 3 hp, 3,600 rpm, 182T frame, 12½ × 3 in radial wheel, three-phase (208/230/460 V for the M suffix, inferred from the table layout).
- Airflow: 1,171 CFM at ¼ in, 1,117 at 1 in, 1,004 at 3 in, 911 at 4 in, 765 at 6 in, 549 at 8 in static pressure.
- Must not run below the sheet's minimum static pressure (motor overload); the duct and nozzle must provide back-pressure.
- Ships with bottom horizontal discharge, rotatable in 45° steps.
- The literature's dimension table (A through X; A = 17 in) is not labelled, so the model uses approximate sizes: 17 in scroll housing and about 9 × 14 in motor. Outlet 4 in wide × 5 in tall, per Dan.

Layout per 4 ft module (Dan, 2026-12-06):

- **Mounting (revised):** the blower hangs on a steel bracket bolted to the outside face of the blower-side wall, axis along the wall, centred on its module. The bottom of the blower outlet is level with the raised duct inlet floor, 8.3 in above the top of the blocks (rev D, 2026-12-07; earlier revisions had it level with the block top).
- **Discharge:** the housing is rotated (45° steps allowed) to top horizontal discharge, so air leaves the top of the housing moving horizontally across the firebox.
- **Duct (rev D, 2026-12-07):** 12 ga HR steel. Bolts straight to the blower outlet at the outer wall face and runs the full 2 ft wall thickness. In plan it is a triangle, 4 in wide at the mouth widening to 48 in at the inner edge. Inside it tapers from 5 in tall at the mouth to 2 in at the face. The top plate slopes down 25° toward the fire. The face end sits on the wall cap and the inlet end is raised so the inside floor is 8.30 in above the cap there; because the inlet is taller than the face, the floor slopes 18.8°, not 25°. The side plates run down to the wall cap (13.30 in tall at the inlet, 2.11 in at the face) and carry the duct; the bottom plate fits between them. The inlet end is open below the floor. An L2×2×3/16 base angle, 25.5 in long, is welded along the foot of each side plate with two 7/16 holes for 3/8 wedge anchors. It starts 2 in from the inlet end to clear the block's outer edge and stops about 5 in short of the face to clear the neighbouring duct, so it cannot run the side plate's full 32.4 in. The 4 × 5 in mouth matches the blower outlet.
- **Nozzle slots:** stadium-shaped (flat top and bottom, semicircular ends), 1 in overall length × ½ in tall, ½ in apart (1½ in pitch). Each slot is 0.446 in². The shop drawings use 31 slots per duct (13.8 in² open per blower) so neighbouring ducts fit on 48 in centres. The operating-point table below was computed for 32 slots (14.3 in²); with 31, pressure is slightly higher and flow slightly lower.

Geometry as modelled (housing size approximate):

- Housing (about 17 in) is entirely outboard of the wall; its centre is roughly level with the wall top. The bracket shelf is about 5.8 in below the wall top (assuming 14.12 in from blower base to outlet bottom).
- Duct length is 24 in, mouth to slot face.
- The slot centreline is 1.11 in above the wall cap.

Estimated operating point per blower (fan curve intersected with slot orifice flow, Q = Cd·A·4005·√SP):

| Slot Cd | Static pressure | Airflow | Jet velocity | Per ft of curtain |
|---|---|---|---|---|
| 0.62 | 7.1 in | 657 CFM | 54 m/s | 164 CFM/ft |
| 0.80 | 5.9 in | 772 CFM | 49 m/s | 193 CFM/ft |
| 1.00 | 4.7 in | 862 CFM | 44 m/s | 216 CFM/ft |

This is within the published curve (up to 8 in SP), and well above its low-pressure end, so the motor-overload warning shouldn't apply. Duct and mouth losses are ignored.

## Shop drawings

Rev D quote package (2026-12-07) is in `drawings/`: a 4-sheet PDF plus DXF flat patterns. The duct is 12 ga HR steel (Dan's choice, rev D; was 11 ga), with the 25° tilted top and A1 base angles described above. The inside face width is 47.50 in so neighbouring ducts fit on 48 in centres, which gives 31 slots per duct (13.8 in² open) rather than 32. The bracket is 3/8 A36 plate bolted to the outer face of the top course with 1/2 in wedge anchors. See `drawings/README.md`.

## Assumptions

- Four walls (two end walls).
- No floor; the blocks sit directly on compacted dirt.
- No refractory lining, block reinforcement or wall ties are modelled.

## Not yet designed

- Slot aim (angle down across the opening) and air distribution along the slots.
- Wall bracket design and anchoring into the block, duct hold-downs on the cap, and heat protection for the duct and blower.
- Lifting inserts in the blocks, foundation or pad, ash removal, and electrical supply (3 hp three-phase × number of blowers).

## Sources

- Canarm PW Series literature: https://cdn.shopify.com/s/files/1/0972/5538/files/PW_Series_lit.pdf
- Spec sheet from the brief: https://assets.northerntool.com/products/706/documents/manuals/7064091.pdf
