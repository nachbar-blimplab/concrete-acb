# Shop drawings: slot duct and PW-12M wall bracket (rev D, 2026-12-07)

Quote package for a steel shop.

- `ACB-shop-drawings-duct-bracket-revD.pdf`: 4 sheets, ANSI B (11 × 17).
  1. Slot duct assembly (plan, centreline section, nozzle face, slot detail, BOM, notes)
  2. Slot duct part flat patterns
  3. PW-12M wall bracket assembly (elevation, section through wall, BOM, notes)
  4. Wall bracket parts
- `dxf/`: flat patterns in inches, one part per file, layer CUT (laser or plasma).

## What to quote

Quantity 2 and 4 of each:

| Assembly | Parts | Material | Approx. weight |
|---|---|---|---|
| Slot duct | B1, T1, S1 ×2, F1 (31 slots), FL1, A1 ×2 | 12 ga (0.105) HR steel, 1/4 plate flange, L2×2×3/16 × 25.50 base angles welded to the side plates (2 anchor holes each) | 72 lb |
| Wall bracket | BP1, SH1, G1 ×2 | 3/8 A36 plate | 136 lb |

Burner needs 2 of each for the 8 ft unit, plus 1 of each per added 4 ft.

## Items to confirm before cutting (also flagged on the drawings)

- FL1 inlet flange bolt pattern is nominal: match to the PW-12M outlet flange.
- Bracket shelf height (nominal 5.82 below block top) assumes 14.12 in from blower base to outlet bottom, with the outlet bottom at the raised duct inlet floor (8.30 above block): verify with the blower in hand.
- Blower base holes in the shelf are field drilled.
- Blower: PW-12M shipping weight 135 lb; design weight 200 lb; bracket designed for 400 lb.

Regenerate with `python3 tools/shopdwg.py` (needs reportlab and ezdxf).

## Revisions

- A (2026-12-06): first issue.
- B (2026-12-06): removed internal posts P1 (and their holes in T1); anchor clips C1 detailed as angle welded to the side plates S1, not the bottom plate; blower design weight 150 lb (shipping weight 135 lb).
- C (2026-12-06): title block reads Nextchar; blower design weight 200 lb (bracket design load 400 lb).
- D (2026-12-07): duct top slopes down 25° to the fire; face end on the block, inlet floor raised 8.30 in (floor slopes 18.8°); side plates S1 run full height to the block; B1 fits between the side plates; anchor clips C1 replaced by L2×2×3/16 base angles A1 along each side plate with 2 anchor holes each; 12 ga instead of 11 ga; bracket shelf and back plate raised to suit. A1 has no DXF (stock angle, cut and drill).
