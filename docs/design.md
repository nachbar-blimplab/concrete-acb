# Concrete-block air curtain burner: design v0.2

Status: v0.2, 2026-12-06 (pinwheel corners). Render: `render/index.html` (published as a private Claude artifact).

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

The 8 ft cube needs no 8 ft blocks. 8 ft blocks could replace pairs of 4 ft blocks on the long walls of longer units, but that breaks the "one 4 ft column per module" rule, so they are left out for now.

## Course pattern (pinwheel)

Confirmed by Dan 2026-12-06: every outside wall is 12 ft (for the 8 ft cube). Each course of each wall is one 4 ft block plus one 6 ft block (10 ft) and gains the last 2 ft from the perpendicular wall at one end.

Coordinates in feet: x along the length (outside 0 to X = L+4, inside 2 to L+2), z across (outside 0 to 12). Blower-side long wall is z 0–2, far long wall z 10–12, near end wall x 0–2, far end wall x L+2 to L+4. L = inside length.

| Wall | Odd courses (1, 3) | Even courses (2, 4) |
|---|---|---|
| Blower side (z 0–2) | x 0 to L+2 (laps near corner) | x 2 to L+4 (laps far corner) |
| Far end (x L+2 to L+4) | z 0–10 (laps blower-side corner) | z 2–12 (laps far-side corner) |
| Far side (z 10–12) | x 2 to L+4 (laps far corner) | x 0 to L+2 (laps near corner) |
| Near end (x 0–2) | z 2–12 (laps far-side corner) | z 0–10 (laps blower-side corner) |

- Every wall starts with its 6 ft block at its low-coordinate end, then 4 ft blocks.
- The walls shift 2 ft between courses, so the 6/4 joint moves 2 ft too. For example, the blower-side wall has its joint at x = 6 ft on odd courses and at x = 8 ft on even courses. No vertical joint lines up with one in the course above or below, and each corner alternates which wall runs through it.
- Longer units: each 4 ft module adds one 4 ft block per long wall per course. End walls stay 6 + 4.
- A script check confirmed no overlaps, no gaps and no aligned joints for L = 8 to 24 ft.

## Block schedule

| Inside length | 4 ft | 6 ft | Total blocks | Weight |
|---|---|---|---|---|
| 8 ft (first build) | 16 | 16 | 32 | 48.0 tons |
| 12 ft | 24 | 16 | 40 | 57.6 tons |
| 16 ft | 32 | 16 | 48 | 67.2 tons |
| +4 ft | +8 | — | +8 | +9.6 tons |

Outside footprint: 12 ft × (L + 4) ft. The 8 ft build is 12 × 12 ft.

## Air system

Canarm PW-12M direct-drive pressure blower (from the Canarm PW Series literature):

- 3 hp, 3,600 rpm, 182T frame, 12½ × 3 in radial wheel, three-phase (208/230/460 V for the M suffix, inferred from the table layout).
- Airflow: 1,171 CFM at ¼ in, 1,117 at 1 in, 1,004 at 3 in, 911 at 4 in, 765 at 6 in, 549 at 8 in static pressure.
- Must not run below the sheet's minimum static pressure (motor overload); the duct and nozzle must provide back-pressure.
- Ships with bottom horizontal discharge, rotatable in 45° steps; turned to discharge up here.
- The literature's dimension table (A through X; A = 17 in) is not labelled, so the model uses approximate sizes: 17 in scroll housing, about 9 in × 14 in motor, 5 × 4 in outlet transitioning to a 6 in round riser.

Layout per 4 ft module:

- Blower on a steel stand on grade outside the blower-side wall, centred on its module.
- Riser runs up the outside face of the wall, over the cap and into the back of the manifold.
- Manifold: 4 ft long, about 10 × 10 in, on the inner edge of the blower-side wall cap, with a slot nozzle on its inside face aimed across the opening and slightly down at the far wall.

For the 8 ft build: 2 blowers, about 2,000 CFM at 3 in SP, about 250 CFM per foot of curtain.

## Assumptions

- Four walls (two end walls).
- No floor; the blocks sit directly on compacted dirt.
- No refractory lining, block reinforcement or wall ties are modelled.

## Not yet designed

- Nozzle slot width and angle (sizing it against the blower curve to keep it above the minimum static pressure).
- Manifold hold-downs and thermal protection for the manifold, riser and blower.
- Lifting inserts in the blocks, foundation or pad, ash removal, and electrical supply (3 hp three-phase × number of blowers).

## Sources

- Canarm PW Series literature: https://cdn.shopify.com/s/files/1/0972/5538/files/PW_Series_lit.pdf
- Spec sheet from the brief: https://assets.northerntool.com/products/706/documents/manuals/7064091.pdf
