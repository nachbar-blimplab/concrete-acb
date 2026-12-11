# Airflow hand calculation: PW-12M blower and rev D slot duct

2026-12-11. For one 4 ft module (one blower, one duct), as drawn in shop drawings rev D.

## Inputs and assumptions

- **Blower:** Canarm PW-12M, 3 hp, 3600 rpm. Fan curve from the Canarm PW literature, static pressure (in w.c.) against CFM: 0.25 / 1171, 1 / 1117, 3 / 1004, 4 / 911, 6 / 765, 8 / 549. Linear interpolation between points.
- **Air:** standard, 70 °F, sea level, ρ = 0.075 lb/ft³. The blower draws ambient air. Velocity from pressure: V (fpm) = 4005·√ΔP (in w.c.), which is √(2ΔP/ρ) in US units.
- **Slots:** 31 per duct, 1.0 × 0.5 in stadium (0.446 in² each). Total A = 13.84 in² = 0.0961 ft².
- **Discharge:** the slots blow into the firebox at 0 in gauge (fire draft ignored). Discharge coefficient Cd is 0.60 to 0.65 for sharp-edged slots in 12 ga plate.
- **Duct:** 4 × 5 in inlet (20 in²), widening to 47.5 × 2 in (95 in²) at the face, 24 in long.
  - The inlet velocity head is VP_o = (V_in/4005)².
  - Pressure recovered in the duct is bracketed. Low case: none. High case: sudden-expansion recovery, 1 − (1 − 20/95)² − (20/95)² = 0.33·VP_o.
  - Wall friction is negligible: about 0.05 in over 2 ft at these velocities.

## Method

The flow is the CFM at which the fan delivers the plenum pressure the slots need:

- Q = Cd · A · 4005 · √P_p
- P_p = SP_fan(Q) + η·VP_o, with η = 0 or 0.33

I solved for Q by bisection along the fan curve.

## Results (per blower)

| Cd | Duct recovery | Q (CFM) | Fan SP (in) | Plenum P_p (in) | Ideal jet velocity √(2ΔP/ρ) | Mean slot velocity Q/A | CFM per slot | CFM per ft of curtain |
|---|---|---|---|---|---|---|---|---|
| 0.60 | none | 624 | 7.30 | 7.30 | 10,800 fpm (55 m/s) | 6,500 fpm (33 m/s) | 20.1 | 156 |
| 0.62 | none | 639 | 7.17 | 7.17 | 10,700 fpm (54 m/s) | 6,650 fpm (34 m/s) | 20.6 | 160 |
| 0.65 | none | 660 | 6.97 | 6.97 | 10,600 fpm (54 m/s) | 6,870 fpm (35 m/s) | 21.3 | 165 |
| 0.60 | 0.33·VP | 637 | 7.18 | 7.62 | 11,050 fpm (56 m/s) | 6,630 fpm (34 m/s) | 20.6 | 159 |
| 0.62 | 0.33·VP | 653 | 7.04 | 7.49 | 10,960 fpm (56 m/s) | 6,800 fpm (35 m/s) | 21.1 | 163 |
| 0.65 | 0.33·VP | 676 | 6.82 | 7.31 | 10,830 fpm (55 m/s) | 7,040 fpm (36 m/s) | 21.8 | 169 |

**Answer:** about 620–680 CFM per blower at 7.0–7.6 in w.c. in the duct. That is 155–170 CFM per foot of curtain.

The jet core leaves each slot at about 55 m/s (10,800 fpm), the ideal velocity at the vena contracta. Averaged over the full slot opening it is about 34 m/s.

For a 32 ft unit, 8 blowers give about 5,000–5,400 CFM.

## Checks

- **Operating point:** the blower runs at about 7 in on the steep end of its curve (published to 8 in). That is well away from the low-pressure end, where the literature warns of motor overload.
- **Distribution across the 31 slots:** this is the main uncertainty. It is rough, not computed.
  - Plenum to slot pressure: the duct inlet velocity is about 4,600 fpm, so VP_o is about 1.3 in. That is roughly 0.18 of the 7.2 in slot pressure drop. Below about 0.3 a plenum usually feeds its outlets fairly evenly.
  - Jet spread: the inlet jet points straight at the middle of the face. At about 11° half-angle it spreads to roughly 13 in wide over 24 in, against a 47.5 in face. The centre ~9 slots will see some impact pressure on top of the plenum static.
  - Jet at the face: if that jet still carries about half its inlet head there (~0.6 in), the centre slots see about 7.8 in and the outer slots about 7.2 in. The velocity ratio is √(7.8/7.2) ≈ 1.04.
  - Estimate: centre slots run about 5% faster than the outer slots, possibly up to 10%. The outer slots are fed only by plenum static, so they will be at or slightly below the table values.
  - Remedy if testing shows a weak edge: a perforated or V baffle 3–4 in in front of the inlet to break up the jet, or narrower centre slots.
- **Slot tolerance:** ±0.02 in on the 0.50 in height changes the area by about ±3.5%. That moves the flow about ±2% and the velocity barely at all, because the fan curve is steep here.
- **Comparison:** the earlier design-doc estimate (650–860 CFM, 4.7–7.1 in) used 32 slots and Cd up to 1.0. With 31 slots and Cd 0.60–0.65, the low end of that range applies.

## Not included

- Fire-side back-pressure or draft: a few hundredths of an inch, negligible.
- Hot or high-altitude inlet air: CFM stays about the same, pressure and mass flow scale with density.
- Losses from the blower outlet transition.
- Leakage at the duct seams.
