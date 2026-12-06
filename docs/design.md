# Concrete-block air curtain burner: design v0.1

Status: first design, 2026-12-06. Render: `render/index.html` (published as a private Claude artifact).

## Goal

An air curtain burner (ACB) whose firebox is stacked precast concrete blocks, modular in 4 ft lengths.

- Inside: 8 ft wide × 8 ft tall. Length in 4 ft steps; first build is an 8 ft cube.
- Walls: 2 ft thick, four courses of 2 ft high blocks.
- Air: one Canarm PW-12M blower and one 4 ft manifold per 4 ft of length, all on one long side.

## Blocks

All blocks are 2 × 2 ft in section.

| Block | Use | Weight (150 lb/ft³) |
|---|---|---|
| 2 × 2 × 4 ft | Long-wall modules; filler in full-width end courses | 2,400 lb |
| 2 × 2 × 6 ft | One per long wall per course: shifts the stagger and laps a corner | 3,600 lb |
| 2 × 2 × 8 ft | End walls | 4,800 lb |

**Open question for Dan:** the brief listed 4 ft and 8 ft blocks but also "one 6-foot block" per course. This design reads that as a third size, 2 × 2 × 6 ft (= 4 ft + the 2 ft end-wall thickness). If only 4 ft and 8 ft blocks are wanted, the corners can lap with an 8 + 4 / 8 pattern instead. (Note: 2 × 2 × 6 ft is the common "ecology block" size, which may make the 6 ft block easy to source.)

## Course pattern

Coordinates in feet: x along the length (outside 0 to L+4, inside 2 to L+2), z across (outside 0 to 12). Blower-side long wall is z 0–2, far long wall z 10–12. L = inside length.

**Odd courses (1, 3)**
- Long walls (both): 6 ft block at x 0–6 (laps the near corner), then 4 ft blocks to x = L+2.
- Near end wall: one 8 ft block at z 2–10, between the long walls.
- Far end wall: full width, 8 ft (z 0–8) + 4 ft (z 8–12), lapping both far corners.

**Even courses (2, 4)**
- Near end wall: full width, 4 ft (z 0–4) + 8 ft (z 4–12), lapping both near corners.
- Long walls (both): 6 ft block at x 2–8, then 4 ft blocks to x = L+4 (lapping the far corners).
- Far end wall: one 8 ft block at z 2–10.

Long-wall joints fall at x = 6, 10, 14 … on odd courses and x = 8, 12, 16 … on even courses, so no joint lines up with one in the course above or below. End-wall joints alternate the same way. Each added 4 ft module adds exactly one 4 ft block per long wall per course; the 6 ft and 8 ft counts stay fixed. A script check confirmed no overlaps, no gaps and no aligned joints for L = 8 to 24 ft.

## Block schedule

| Inside length | 4 ft | 6 ft | 8 ft | Total blocks | Weight |
|---|---|---|---|---|---|
| 8 ft (first build) | 12 | 8 | 8 | 28 | 48.0 tons |
| 12 ft | 20 | 8 | 8 | 36 | 57.6 tons |
| 16 ft | 28 | 8 | 8 | 44 | 67.2 tons |
| +4 ft | +8 | — | — | +8 | +9.6 tons |

Outside footprint: 12 ft × (L + 4) ft. 8 ft build: 12 × 12 ft.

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

- Four walls (two end walls), because the brief mentions corners.
- No floor; the blocks sit directly on compacted dirt.
- No refractory lining, block reinforcement or wall ties are modelled.

## Not yet designed

- Nozzle slot width and angle (sizing it against the blower curve to keep it above the minimum static pressure).
- Manifold hold-downs and thermal protection for the manifold, riser and blower.
- Lifting inserts in the blocks, foundation or pad, ash removal, and electrical supply (3 hp three-phase × number of blowers).

## Sources

- Canarm PW Series literature: https://cdn.shopify.com/s/files/1/0972/5538/files/PW_Series_lit.pdf
- Spec sheet from the brief: https://assets.northerntool.com/products/706/documents/manuals/7064091.pdf
