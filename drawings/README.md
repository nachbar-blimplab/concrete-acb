# Shop drawings: slot duct and PW-12M wall bracket (rev C, 2026-12-06)

Quote package for a steel shop.

- `ACB-shop-drawings-duct-bracket-revC.pdf`: 4 sheets, ANSI B (11 × 17).
  1. Slot duct assembly (plan, centreline section, nozzle face, slot detail, BOM, notes)
  2. Slot duct part flat patterns
  3. PW-12M wall bracket assembly (elevation, section through wall, BOM, notes)
  4. Wall bracket parts
- `dxf/`: flat patterns in inches, one part per file, layer CUT (laser or plasma).

## What to quote

Quantity 2 and 4 of each:

| Assembly | Parts | Material | Approx. weight |
|---|---|---|---|
| Slot duct | B1, T1, S1 ×2, F1 (31 slots), FL1, C1 ×4 | 11 ga (0.120) HR steel, 1/4 plate flange, L1-1/2×1-1/2×3/16 angle clips welded to the side plates | 59 lb |
| Wall bracket | BP1, SH1, G1 ×2 | 3/8 A36 plate | 123 lb |

Burner needs 2 of each for the 8 ft unit, plus 1 of each per added 4 ft.

## Items to confirm before cutting (also flagged on the drawings)

- FL1 inlet flange bolt pattern is nominal: match to the PW-12M outlet flange.
- Bracket shelf height (nominal 14.00 below block top) depends on the blower's base-to-outlet height: verify with the blower in hand.
- Blower base holes in the shelf are field drilled.
- Blower: PW-12M shipping weight 135 lb; design weight 200 lb; bracket designed for 400 lb.

Regenerate with `python3 tools/shopdwg.py` (needs reportlab and ezdxf).

## Revisions

- A (2026-12-06): first issue.
- B (2026-12-06): removed internal posts P1 (and their holes in T1); anchor clips C1 detailed as angle welded to the side plates S1, not the bottom plate; blower design weight 150 lb (shipping weight 135 lb).
- C (2026-12-06): title block reads Nextchar; blower design weight 200 lb (bracket design load 400 lb).
