"""Generate shop drawings (PDF) and DXF flat patterns for the ACB slot duct and PW-12M wall bracket.
All dimensions in inches. Run: python3 tools/shopdwg.py  (writes drawings/)"""
import math, os, datetime
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import ezdxf

OUT = os.path.join(os.path.dirname(__file__), '..', 'drawings')
DATE = '2026-12-07'
REV = 'D'

# ---------------- design data ----------------
t = 0.1046           # 12 ga duct sheet
GA = '12 ga (0.105) HR steel'
tf = 0.25            # inlet flange plate
tb = 0.375           # bracket plate
L = 24.0             # duct length in plan (wall thickness), inlet flange inner face to face plate inner face
WI_IN, HI_IN = 4.0, 5.0      # inside at inlet
WI_FACE, HI_FACE = 47.5, 2.0  # inside at face
TOP_DEG = 25.0               # top plate tilts down toward the fire at 25 deg
dxw = (WI_FACE - WI_IN) / 2
wall_len = math.hypot(dxw, L)               # side wall length in plan (inside face)
cos_t = L / wall_len
ox = t / cos_t                               # x offset of outer face
W_IN_O, W_FACE_O = WI_IN + 2 * ox, WI_FACE + 2 * ox
RAISE = L * math.tan(math.radians(TOP_DEG)) - (HI_IN - HI_FACE)   # inlet floor rise over outlet floor
BOT_DEG = math.degrees(math.atan2(RAISE, L))
t_bv = t / math.cos(math.radians(BOT_DEG))   # bottom plate vertical thickness
t_top_v = t / math.cos(math.radians(TOP_DEG))
Z_OUT_FLOOR = t_bv                           # inside floor at face (bottom plate underside on block at face)
Z_IN_FLOOR = t_bv + RAISE                    # inside floor at inlet
S1_H_IN, S1_H_OUT = Z_IN_FLOOR + HI_IN, Z_OUT_FLOOR + HI_FACE   # side plate heights (block to underside of T1)
bot_true = math.hypot(L, RAISE)
top_true = L / math.cos(math.radians(TOP_DEG))
F_H = t_bv + HI_FACE + t_top_v              # face plate height (block to top of T1)
N_SLOT, PITCH, SL, SW = 31, 1.5, 1.0, 0.5
SLOT_Z = t_bv + HI_FACE / 2                 # slot centre above face plate bottom (block)
FL_W, FL_H = WI_IN + 4, HI_IN + 4           # flange outside
FL_HOLES = [(-3, -1), (0, -1), (3, -1), (-3, 2.5), (3, 2.5), (-3, 6), (0, 6), (3, 6)]  # rel. to opening bottom centre
ANG_S0, ANG_LEN, ANG_LEG, ANG_T = 2.0, 25.5, 2.0, 0.1875   # base angle along S1 (s = along-wall from inlet)
ANG_HOLES = [3.0, ANG_LEN - 3.0]; ANG_GAUGE = 1.125

# bracket (X along wall from outlet CL, + away from motor; Z from wall cap, down negative; Y out from wall face)
H_BASE = 14.12       # assumed blower base-to-outlet-bottom height (as rev A-C), verify
SHELF_Z = round(Z_IN_FLOOR - H_BASE, 2)      # top of shelf (nominal, +/- adjustment by slots)
BP_X0, BP_X1, BP_Z0, BP_Z1 = -19.0, 7.0, -22.0, SHELF_Z
SH_D = 22.0          # shelf depth from wall face
G_X = [-17.5, 5.5]
G_V, G_H = SHELF_Z - tb - BP_Z0, 18.0  # gusset legs (vertical below shelf, horizontal under shelf)
ANC_X = [-15.0, -6.0, 3.0]
ANC_Z = [-10.5, -18.5]

def area_trap(a, b, h): return (a + b) / 2 * h
STEEL = 0.2836
parts_duct = [
    ('B1', 'Bottom plate (sloped, fits between S1)', GA, 1, area_trap(WI_IN, WI_FACE, bot_true) * t * STEEL),
    ('T1', 'Top plate (25 deg)', GA, 1, area_trap(W_IN_O, W_FACE_O, top_true) * t * STEEL),
    ('S1', 'Side plate, full height to block', GA, 2, area_trap(S1_H_IN, S1_H_OUT, wall_len) * t * STEEL),
    ('F1', 'Nozzle face plate, 31 slots', GA, 1, W_FACE_O * F_H * t * STEEL),
    ('FL1', 'Inlet flange', '1/4 A36 plate', 1, (FL_W * FL_H - WI_IN * HI_IN) * tf * STEEL),
    ('A1', f'Base angle L2x2x3/16 x {ANG_LEN:.2f} lg, welded to S1', 'A36 angle', 2, 2.44 / 12 * ANG_LEN),
]
parts_br = [
    ('BP1', 'Back plate', '3/8 A36 plate', 1, (BP_X1 - BP_X0) * (BP_Z1 - BP_Z0) * tb * STEEL),
    ('SH1', 'Shelf plate', '3/8 A36 plate', 1, (BP_X1 - BP_X0) * SH_D * tb * STEEL),
    ('G1', 'Gusset', '3/8 A36 plate', 2, 0.5 * G_V * G_H * tb * STEEL),
]

# ---------------- PDF helpers ----------------
PW, PH = 17 * inch, 11 * inch
class View:
    def __init__(s, c, ox, oy, scale): s.c, s.ox, s.oy, s.k = c, ox, oy, scale
    def p(s, x, y): return (s.ox + x * s.k) * inch, (s.oy + y * s.k) * inch
    def line(s, x1, y1, x2, y2, w=0.9, dash=None):
        c = s.c; c.setLineWidth(w); c.setDash(*(dash or ([], 0))); c.line(*s.p(x1, y1), *s.p(x2, y2)); c.setDash([], 0)
    def poly(s, pts, w=1.1, close=True, dash=None, fill=False):
        c = s.c; c.setLineWidth(w); c.setDash(*(dash or ([], 0)))
        path = c.beginPath(); path.moveTo(*s.p(*pts[0]))
        for q in pts[1:]: path.lineTo(*s.p(*q))
        if close: path.close()
        c.drawPath(path, stroke=1, fill=1 if fill else 0); c.setDash([], 0)
    def circle(s, x, y, r, w=0.8): s.c.setLineWidth(w); s.c.circle(*s.p(x, y), r * s.k * inch)
    def slot(s, x, y, l, h, vertical=False, w=0.7):
        r = h / 2; c = s.c; c.setLineWidth(w)
        if not vertical:
            s.line(x - l/2 + r, y - r, x + l/2 - r, y - r, w); s.line(x - l/2 + r, y + r, x + l/2 - r, y + r, w)
            cx1, cy = s.p(x + l/2 - r, y); cx0, _ = s.p(x - l/2 + r, y); rr = r * s.k * inch
            c.arc(cx1 - rr, cy - rr, cx1 + rr, cy + rr, -90, 180); c.arc(cx0 - rr, cy - rr, cx0 + rr, cy + rr, 90, 180)
        else:
            s.line(x - r, y - l/2 + r, x - r, y + l/2 - r, w); s.line(x + r, y - l/2 + r, x + r, y + l/2 - r, w)
            cx, cy1 = s.p(x, y + l/2 - r); _, cy0 = s.p(x, y - l/2 + r); rr = r * s.k * inch
            c.arc(cx - rr, cy1 - rr, cx + rr, cy1 + rr, 0, 180); c.arc(cx - rr, cy0 - rr, cx + rr, cy0 + rr, 180, 180)
    def text(s, x, y, txt, size=8, anchor='l', bold=False):
        c = s.c; c.setFont('Helvetica-Bold' if bold else 'Helvetica', size); X, Y = s.p(x, y)
        {'l': c.drawString, 'c': c.drawCentredString, 'r': c.drawRightString}[anchor](X, Y, txt)
    def dim(s, x1, y1, x2, y2, off, txt=None, size=7.5):
        """aligned dimension; off = paper inches, perpendicular (left of p1->p2 is +)"""
        c = s.c; P1, P2 = s.p(x1, y1), s.p(x2, y2)
        dx, dy = P2[0] - P1[0], P2[1] - P1[1]; Ln = math.hypot(dx, dy)
        if Ln == 0: return
        ux, uy = dx / Ln, dy / Ln; nx, ny = -uy, ux; o = off * inch
        A = (P1[0] + nx * o, P1[1] + ny * o); B = (P2[0] + nx * o, P2[1] + ny * o)
        c.setLineWidth(0.4); sg = 1 if o >= 0 else -1
        c.line(P1[0] + nx * 3 * sg, P1[1] + ny * 3 * sg, A[0] + nx * 4 * sg, A[1] + ny * 4 * sg)
        c.line(P2[0] + nx * 3 * sg, P2[1] + ny * 3 * sg, B[0] + nx * 4 * sg, B[1] + ny * 4 * sg)
        c.line(*A, *B)
        for (Q, d) in ((A, 1), (B, -1)):
            a = 6; w = 1.8
            path = c.beginPath(); path.moveTo(*Q)
            path.lineTo(Q[0] + d * ux * a + nx * w, Q[1] + d * uy * a + ny * w)
            path.lineTo(Q[0] + d * ux * a - nx * w, Q[1] + d * uy * a - ny * w); path.close()
            c.drawPath(path, stroke=0, fill=1)
        val = txt if txt is not None else f'{math.hypot(x2 - x1, y2 - y1):.2f}'
        ang = math.degrees(math.atan2(uy, ux))
        if ang > 90.5 or ang < -89.5: ang += 180
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        c.saveState(); c.translate(mx, my); c.rotate(ang)
        c.setFont('Helvetica', size); tw = c.stringWidth(val, 'Helvetica', size)
        c.setFillColorRGB(1, 1, 1); c.rect(-tw / 2 - 1.5, -size * 0.35, tw + 3, size * 1.1, stroke=0, fill=1)
        c.setFillColorRGB(0, 0, 0); c.drawCentredString(0, -size * 0.25, val); c.restoreState()
    def leader(s, x, y, tx, ty, txt, size=7.5):
        c = s.c; P = s.p(x, y); T = s.p(tx, ty); c.setLineWidth(0.4); c.line(*P, *T)
        c.circle(*P, 1.2, stroke=0, fill=1); c.setFont('Helvetica', size)
        (c.drawString if T[0] >= P[0] else c.drawRightString)(T[0] + (2 if T[0] >= P[0] else -2), T[1] - 2.5, txt)

def frame(c, title, sheet, nsheets, scale_note):
    c.setLineWidth(1.6); c.rect(0.4 * inch, 0.4 * inch, PW - 0.8 * inch, PH - 0.8 * inch)
    # title block
    x0, y0, w, h = PW - 6.6 * inch, 0.4 * inch, 6.2 * inch, 1.35 * inch
    c.setLineWidth(1.0); c.rect(x0, y0, w, h)
    c.line(x0, y0 + 0.9 * inch, x0 + w, y0 + 0.9 * inch); c.line(x0, y0 + 0.45 * inch, x0 + w, y0 + 0.45 * inch)
    for fx in (2.6, 4.2, 5.2): c.line(x0 + fx * inch, y0, x0 + fx * inch, y0 + 0.45 * inch)
    c.setFont('Helvetica-Bold', 12); c.drawString(x0 + 0.1 * inch, y0 + 1.07 * inch, title)
    c.setFont('Helvetica', 8); c.drawString(x0 + 0.1 * inch, y0 + 0.62 * inch, 'Concrete-block air curtain burner, PW-12M duct and wall bracket   |   Nextchar / D. Nachbar')
    c.setFont('Helvetica', 6.5)
    for fx, lab, val in ((0.1, 'DWG NO.', f'ACB-SD-{sheet:02d}'), (2.7, 'DATE', DATE), (4.3, 'REV', REV), (5.3, 'SHEET', f'{sheet} OF {nsheets}')):
        c.drawString(x0 + fx * inch, y0 + 0.33 * inch, lab)
    c.setFont('Helvetica-Bold', 9)
    for fx, val in ((0.1, f'ACB-SD-{sheet:02d}'), (2.7, DATE), (4.3, REV), (5.3, f'{sheet} OF {nsheets}')):
        c.drawString(x0 + fx * inch, y0 + 0.1 * inch, val)
    c.setFont('Helvetica', 7)
    c.drawString(0.55 * inch, 0.55 * inch, f'UNLESS NOTED: DIMENSIONS IN INCHES. TOL: CUT +/-0.03, ASSY +/-0.06, ANGLES +/-1 DEG. BREAK SHARP EDGES. {scale_note}  DO NOT SCALE DRAWING.')

def notes(c, x, y, title, lines, size=7.5, lead=10.5):
    c.setFont('Helvetica-Bold', 9); c.drawString(x * inch, y * inch, title)
    c.setFont('Helvetica', size); yy = y * inch - 13
    for ln in lines:
        c.drawString(x * inch, yy, ln); yy -= lead
    return yy / inch

def table(c, x, y, cols, rows, widths, size=7.5, rh=0.19):
    X = [x] + [x + sum(widths[:i + 1]) for i in range(len(widths))]
    c.setLineWidth(0.6); n = len(rows) + 1
    c.rect(x * inch, (y - n * rh) * inch, sum(widths) * inch, n * rh * inch)
    for i in range(1, n): c.line(x * inch, (y - i * rh) * inch, X[-1] * inch, (y - i * rh) * inch)
    for xx in X[1:-1]: c.line(xx * inch, (y - n * rh) * inch, xx * inch, y * inch)
    for r, row in enumerate([cols] + rows):
        c.setFont('Helvetica-Bold' if r == 0 else 'Helvetica', size)
        for i, v in enumerate(row): c.drawString((X[i] + 0.05) * inch, (y - (r + 1) * rh + 0.055) * inch, str(v))

# ---------------- geometry for views ----------------
def duct_plan_outline():  # outside of side walls, plan coords (x across, y along; y=0 inlet flange inner face)
    a, b = W_IN_O / 2, W_FACE_O / 2
    return [(-a, 0), (a, 0), (b, L), (-b, L)]

def angle_plan(sx):
    ux, uy = sx * dxw / wall_len, L / wall_len
    nx, ny = sx * cos_t, -dxw / wall_len
    x0, y0 = sx * W_IN_O / 2, 0.0
    p0 = (x0 + ux * ANG_S0, y0 + uy * ANG_S0); p1 = (x0 + ux * (ANG_S0 + ANG_LEN), y0 + uy * (ANG_S0 + ANG_LEN))
    holes = [(x0 + ux * (ANG_S0 + h) + nx * ANG_GAUGE, y0 + uy * (ANG_S0 + h) + ny * ANG_GAUGE) for h in ANG_HOLES]
    return [p0, p1, (p1[0] + nx * ANG_LEG, p1[1] + ny * ANG_LEG), (p0[0] + nx * ANG_LEG, p0[1] + ny * ANG_LEG)], holes

def clip_plan(sx, cy):
    # clip footprint in plan: 2.00 along side wall centred at plan y=cy, flat leg 1.50 outboard of S1 outer face
    ux, uy = sx * dxw / wall_len, L / wall_len          # along wall (inlet -> face)
    nx, ny = sx * cos_t, -dxw / wall_len                 # outward normal
    x0 = sx * (W_IN_O / 2 + (W_FACE_O - W_IN_O) / 2 * cy / L)
    s0 = 1.0 / uy                                         # half-length along wall in plan units
    p0 = (x0 - ux * 1.0, cy - uy * 1.0); p1 = (x0 + ux * 1.0, cy + uy * 1.0)
    return [p0, p1, (p1[0] + nx * 1.5, p1[1] + ny * 1.5), (p0[0] + nx * 1.5, p0[1] + ny * 1.5)]

def sheet1(c):
    frame(c, 'SLOT DUCT - ASSEMBLY', 1, 4, 'SCALE: AS NOTED.')
    # PLAN (1:4), inlet at bottom, face at top
    v = View(c, 5.0, 5.3, 1/6)
    v.poly(duct_plan_outline())
    a, b = WI_IN / 2, WI_FACE / 2
    v.poly([(-a, 0), (a, 0), (b, L), (-b, L)], w=0.5, dash=([3, 2], 0))  # inside (hidden)
    v.poly([(-FL_W/2, -tf), (FL_W/2, -tf), (FL_W/2, 0), (-FL_W/2, 0)], w=1.0)  # flange edge
    v.poly([(-W_FACE_O/2, L), (W_FACE_O/2, L), (W_FACE_O/2, L + t), (-W_FACE_O/2, L + t)], w=1.0)
    for sx in (-1, 1):
        poly, holes = angle_plan(sx); v.poly(poly, w=0.7)
        for hx, hy in holes: v.circle(hx, hy, 0.219, w=0.5)
    v.dim(-a, -tf, a, -tf, -0.45, f'{WI_IN:.2f} INSIDE')
    v.dim(-b, L + t, b, L + t, 0.55, f'{WI_FACE:.2f} INSIDE')
    v.dim(-W_FACE_O/2, L + t, W_FACE_O/2, L + t, 0.85, f'{W_FACE_O:.2f} OUTSIDE')
    v.dim(W_FACE_O/2 + 0.5, 0, W_FACE_O/2 + 0.5, L, -0.35, f'{L:.2f}')
    poly, _ = angle_plan(-1); mx, my = (poly[1][0] + poly[2][0]) / 2, (poly[1][1] + poly[2][1]) / 2
    v.leader(mx, my, mx + 9, my + 2.5, 'A1 BASE ANGLE (2) ON S1, SEE SHT 2')
    v.text(0, -5.5, 'PLAN VIEW   SCALE 1:6', 9, 'c', True)
    v.text(0, -6.6, 'INLET AT BOTTOM (OUTER WALL FACE); SLOT FACE AT TOP (FIRE SIDE)', 7, 'c')
    # SIDE SECTION on centreline, inlet left
    s = View(c, 1.9, 1.3, 1/6)
    zf = lambda y: Z_OUT_FLOOR + RAISE * (1 - y / L)
    zt = lambda y: zf(y) + HI_IN + (HI_FACE - HI_IN) * y / L
    s.poly([(0, zf(0)), (L, zf(L)), (L, zf(L) - t_bv), (0, zf(0) - t_bv)], w=1.0)            # bottom plate
    s.poly([(0, zt(0)), (L, zt(L)), (L, zt(L) + t_top_v), (0, zt(0) + t_top_v)], w=1.0)    # top plate
    s.poly([(L, 0), (L + t, 0), (L + t, F_H), (L, F_H)], w=1.0)                            # face plate
    s.poly([(-tf, Z_IN_FLOOR - 2), (0, Z_IN_FLOOR - 2), (0, Z_IN_FLOOR + HI_IN + 2), (-tf, Z_IN_FLOOR + HI_IN + 2)], w=1.0)  # flange
    s.poly([(0, 0), (L, 0), (L, S1_H_OUT), (0, S1_H_IN)], w=0.5, dash=([4, 2], 0))          # side plate beyond
    s.line(-3, 0, L + 3, 0, w=0.5, dash=([6, 2, 1, 2], 0)); s.text(L + 3.2, -0.6, 'TOP OF BLOCK', 6.5)
    s.dim(-tf, Z_IN_FLOOR, -tf, Z_IN_FLOOR + HI_IN, 0.35, f'{HI_IN:.2f}')
    s.dim(-tf, 0, -tf, Z_IN_FLOOR, 0.35, f'{Z_IN_FLOOR:.2f}')
    s.dim(L + t, Z_OUT_FLOOR, L + t, Z_OUT_FLOOR + HI_FACE, -0.3, f'{HI_FACE:.2f}')
    s.dim(0, S1_H_IN + 2.4, L, S1_H_IN + 2.4, 0.0, f'{L:.2f}')
    s.dim(L + t, 0, L + t, SLOT_Z, -0.7, f'{SLOT_Z:.2f}')
    s.dim(0, 0, 0, S1_H_IN, 0.85, f'{S1_H_IN:.2f}')
    s.text(L * 0.42, zt(L * 0.42) + 1.4, f'TOP {TOP_DEG:.0f} DEG', 7.5, 'l', True)
    s.text(L * 0.45, zf(L * 0.45) - 2.4, f'FLOOR {BOT_DEG:.1f} DEG', 7.5, 'l', True)
    s.text(4.5, 1.2, 'S1 (BEYOND) TO BLOCK', 6, 'l')
    s.text(L / 2, -2.4, 'SECTION ON CENTRELINE   SCALE 1:6', 9, 'c', True)
    s.text(L / 2, -3.5, 'TOP 25 DEG DOWN TO FIRE; FACE END ON BLOCK; INLET RAISED', 7, 'c')
    # FACE VIEW (1:4) with slots, plus detail at 2:1
    f = View(c, 10.45, 6.0, 1/8)
    f.poly([(0, 0), (W_FACE_O, 0), (W_FACE_O, F_H), (0, F_H)], w=1.0)
    x0 = W_FACE_O / 2 - (N_SLOT - 1) * PITCH / 2
    for i in range(N_SLOT): f.slot(x0 + i * PITCH, SLOT_Z, SL, SW, w=0.5)
    f.dim(0, F_H, W_FACE_O, F_H, 0.3, f'{W_FACE_O:.2f}')
    f.dim(x0, 0, x0 + (N_SLOT - 1) * PITCH, 0, -0.3, f'{N_SLOT - 1} X {PITCH:.2f} = {(N_SLOT - 1) * PITCH:.2f}')
    f.text(W_FACE_O / 2, -5.6, 'VIEW FROM FIRE SIDE (NOZZLE FACE)   SCALE 1:8', 9, 'c', True)
    d = View(c, 10.9, 2.75, 1.0)
    d.poly([(0, 0), (2.5, 0)], w=0.6, close=False); d.poly([(0, F_H), (2.5, F_H)], w=0.6, close=False)
    d.slot(0.5, SLOT_Z, SL, SW, w=0.9); d.slot(0.5 + PITCH, SLOT_Z, SL, SW, w=0.9)
    d.dim(0, SLOT_Z + 0.25, 1.0, SLOT_Z + 0.25, 0.32, '1.00')
    d.dim(1.0, SLOT_Z + 0.25, 1.5, SLOT_Z + 0.25, 0.32, '0.50')
    d.dim(0.5, SLOT_Z - 0.25, 2.0, SLOT_Z - 0.25, -0.62, '1.50 PITCH')
    d.dim(2.0, SLOT_Z - 0.25, 2.0, SLOT_Z + 0.25, -0.25, '0.50')
    d.dim(2.5, 0, 2.5, SLOT_Z, -0.55, f'{SLOT_Z:.3f}')
    d.leader(0.95, SLOT_Z + 0.15, 1.9, F_H + 0.5, 'R0.25 BOTH ENDS (FULL RADIUS)')
    d.text(1.25, -0.75, 'DETAIL A - NOZZLE SLOT   SCALE 1:1', 9, 'c', True)
    # BOM + notes
    rows = [[p, n, m, q, f'{w * q:.1f}'] for p, n, m, q, w in parts_duct]
    rows.append(['', 'TOTAL PER DUCT (APPROX.)', '', '', f'{sum(w * q for *_, q, w in parts_duct):.1f}'])
    table(c, 10.45, 10.35, ['PART', 'DESCRIPTION', 'MATERIAL', 'QTY', 'LB'], rows, [0.45, 2.55, 1.65, 0.4, 0.5])
    notes(c, 10.45, 8.3, 'NOTES', [
        '1. Duct dims are INSIDE unless noted. Plates butt-fit as shown; seal-weld all seams airtight',
        '    (continuous fillet or stitch + seal). Duct runs at up to 8 in w.c. (0.3 psi).',
        '2. Fit-up order: S1 (2) > B1 (between S1) > T1 > F1 > FL1 > A1 (2). A1 welds to S1 only.',
        f'3. S1 meets end plates at ~48 deg in plan. B1 slopes {BOT_DEG:.1f} deg, T1 {TOP_DEG:.0f} deg. Bevel or fill with weld.',
        '4. Slots laser or plasma cut; no dross on inside. Slot size is critical: 0.50 +/-0.02 tall.',
        '5. Inlet flange hole pattern is NOMINAL. Verify against PW-12M outlet flange before cutting.',
        '6. Finish: high-temp paint (1200 F) outside, or bare.',
        '7. S1 and A1 bear on block; 2 holes per A1 for 3/8 wedge anchors (by others). Inlet end open below B1.',
        '8. Quantity: 2 per 8 ft burner, +1 per added 4 ft. Please quote 2 and 4.',
    ])
    # isometric
    def iso(x, y, z): return 15.5 + (x - y) * 0.866 * 0.045, 3.0 + (x + y) * 0.5 * 0.045 + z * 0.045
    a, b = W_IN_O / 2, W_FACE_O / 2
    P = {'b0': (-a, 0, 0), 'b1': (a, 0, 0), 'b2': (b, L, 0), 'b3': (-b, L, 0),
         't0': (-a, 0, S1_H_IN), 't1': (a, 0, S1_H_IN), 't2': (b, L, S1_H_OUT), 't3': (-b, L, S1_H_OUT)}
    edges = [('b0', 'b1'), ('b1', 'b2'), ('b2', 'b3'), ('b3', 'b0'), ('t0', 't1'), ('t1', 't2'), ('t2', 't3'), ('t3', 't0'),
             ('b0', 't0'), ('b1', 't1'), ('b2', 't2'), ('b3', 't3')]
    c.setLineWidth(0.8)
    for e1, e2 in edges:
        x1, y1 = iso(*P[e1]); x2, y2 = iso(*P[e2]); c.line(x1 * inch, y1 * inch, x2 * inch, y2 * inch)
    c.setFont('Helvetica-Bold', 9); c.drawCentredString(15.5 * inch, 2.15 * inch, 'ISOMETRIC (NTS)')
    c.setFont('Helvetica', 7); x, y = iso(0, -2, 6); c.drawString(x * inch, y * inch, 'INLET')
    x, y = iso(10, L + 2, 1); c.drawString(x * inch, y * inch, 'SLOT FACE')

def sheet2(c):
    frame(c, 'SLOT DUCT - PART FLAT PATTERNS', 2, 4, 'SCALE: 1:6 UNLESS NOTED.')
    # B1 (inside widths, true length)
    v = View(c, 4.9, 6.0, 1/6)
    a, b = WI_IN / 2, WI_FACE / 2
    v.poly([(-a, 0), (a, 0), (b, bot_true), (-b, bot_true)])
    v.dim(-a, 0, a, 0, -0.3, f'{WI_IN:.3f}'); v.dim(-b, bot_true, b, bot_true, 0.3, f'{WI_FACE:.3f}')
    v.dim(b + 0.5, 0, b + 0.5, bot_true, -0.3, f'{bot_true:.3f} (TRUE LENGTH)')
    v.text(0, bot_true / 2, 'B1 BOTTOM PLATE  12 GA  QTY 1', 8.5, 'c', True)
    v.text(0, bot_true / 2 - 1.8, f'FITS BETWEEN S1. SLOPES {BOT_DEG:.1f} DEG IN ASSY. TRIM TO FIT.', 7, 'c')
    # T1
    a, b = W_IN_O / 2, W_FACE_O / 2
    v = View(c, 4.9, 0.95, 1/6)
    v.poly([(-a, 0), (a, 0), (b, top_true), (-b, top_true)])
    v.dim(-a, 0, a, 0, -0.25, f'{W_IN_O:.3f}'); v.dim(-b, top_true, b, top_true, 0.25, f'{W_FACE_O:.3f}')
    v.dim(b + 0.5, 0, b + 0.5, top_true, -0.3, f'{top_true:.3f} (TRUE LENGTH)')
    v.text(0, 11, 'T1 TOP PLATE  12 GA  QTY 1', 8.5, 'c', True)
    v.text(0, 9.2, f'SITS ON S1. SLOPES {TOP_DEG:.0f} DEG IN ASSY.', 7, 'c')
    # S1
    v = View(c, 10.2, 8.45, 1/8)
    v.poly([(0, 0), (wall_len, 0), (wall_len, S1_H_OUT), (0, S1_H_IN)])
    v.dim(0, 0, wall_len, 0, -0.3, f'{wall_len:.3f} (INSIDE FACE)')
    v.dim(0, 0, 0, S1_H_IN, 0.3, f'{S1_H_IN:.3f}'); v.dim(wall_len, 0, wall_len, S1_H_OUT, -0.3, f'{S1_H_OUT:.3f}')
    zf_s = lambda sv: Z_OUT_FLOOR + RAISE * (1 - sv / wall_len)
    v.line(0, zf_s(0), wall_len, zf_s(wall_len), w=0.4, dash=([4, 2], 0))
    v.text(wall_len * 0.55, zf_s(wall_len * 0.55) + 0.6, 'B1 LINE (UNDERSIDE)', 6, 'c')
    v.text(wall_len / 2, S1_H_IN + 1.3, 'S1 SIDE PLATE  12 GA  QTY 2 (IDENTICAL; FLIP FOR LH/RH)  SCALE 1:8', 8.5, 'c', True)
    v.text(1.0, 2.6, 'BOTTOM EDGE BEARS ON BLOCK. INLET END LEFT.', 6.5, 'l'); v.text(1.0, 0.8, f'PLAN ANGLE {math.degrees(math.acos(cos_t)):.1f} DEG.', 6.5, 'l')
    # F1 at 1:4 with note
    v = View(c, 10.2, 7.3, 1/8)
    v.poly([(0, 0), (W_FACE_O, 0), (W_FACE_O, F_H), (0, F_H)])
    x0 = W_FACE_O / 2 - (N_SLOT - 1) * PITCH / 2
    for i in range(N_SLOT): v.slot(x0 + i * PITCH, SLOT_Z, SL, SW, w=0.4)
    v.dim(0, F_H, W_FACE_O, F_H, 0.25, f'{W_FACE_O:.3f}'); v.dim(W_FACE_O, 0, W_FACE_O, F_H, -0.3, f'{F_H:.3f}')
    v.dim(0, 0, x0, 0, -0.25, f'{x0:.3f}')
    v.text(W_FACE_O / 2, -4.2, f'F1 NOZZLE FACE  12 GA  QTY 1  SCALE 1:8   {N_SLOT} SLOTS PER DETAIL A, SHT 1', 8.5, 'c', True)
    v.text(W_FACE_O / 2, -6.0, f'SLOT CL {SLOT_Z:.3f} ABOVE BOTTOM EDGE. PATTERN CENTRED.', 7, 'c')
    # FL1 at 1:2
    v = View(c, 11.4, 3.4, 1/3)
    v.poly([(-FL_W/2, -2), (FL_W/2, -2), (FL_W/2, HI_IN + 2), (-FL_W/2, HI_IN + 2)])
    v.poly([(-WI_IN/2, 0), (WI_IN/2, 0), (WI_IN/2, HI_IN), (-WI_IN/2, HI_IN)])
    for hx, hz in FL_HOLES: v.circle(hx, hz, 0.203)
    v.dim(-FL_W/2, -2, FL_W/2, -2, -0.3, f'{FL_W:.2f}'); v.dim(FL_W/2, -2, FL_W/2, HI_IN + 2, -0.3, f'{FL_H:.2f}')
    v.dim(-WI_IN/2, HI_IN, WI_IN/2, HI_IN, 0.55, f'{WI_IN:.2f}'); v.dim(-WI_IN/2, 0, -WI_IN/2, HI_IN, 0.55, f'{HI_IN:.2f}')
    v.dim(-3, HI_IN + 2, 3, HI_IN + 2, 0.25, '6.00'); v.dim(-FL_W/2, -1, -FL_W/2, 6, 0.3, '7.00')
    v.text(0, -3.4, 'FL1 INLET FLANGE  1/4 PLATE  QTY 1  SCALE 1:3', 8.5, 'c', True)
    v.text(0, -4.3, '8X DIA 0.406 NOMINAL - VERIFY TO BLOWER', 7, 'c')
    # A1 base angle: flat leg (top view) and section
    v = View(c, 13.6, 5.7, 0.1)
    v.poly([(0, 0), (ANG_LEN, 0), (ANG_LEN, ANG_LEG), (0, ANG_LEG)]); v.line(0, ANG_LEG - ANG_T, ANG_LEN, ANG_LEG - ANG_T, w=0.4, dash=([3, 2], 0))
    for h in ANG_HOLES: v.circle(h, ANG_LEG - ANG_GAUGE, 0.219, w=0.5)
    v.dim(0, 0, ANG_LEN, 0, -0.22, f'{ANG_LEN:.2f}'); v.dim(0, ANG_LEG, ANG_HOLES[0], ANG_LEG, 0.18, f'{ANG_HOLES[0]:.2f}')
    v.dim(ANG_HOLES[1], ANG_LEG, ANG_LEN, ANG_LEG, 0.18, f'{ANG_LEN - ANG_HOLES[1]:.2f}')
    v.text(ANG_LEN / 2, ANG_LEG + 3.6, 'A1 FLAT LEG, TOP VIEW (HEEL AT TOP)  SCALE 1:10', 6.5, 'c')
    k = View(c, 14.3, 4.0, 0.4)
    k.line(-1.2, 0, 2.4, 0, w=0.5, dash=([6, 2, 1, 2], 0)); k.text(-1.2, -0.45, 'BLOCK', 6, 'l')
    k.poly([(0, 0), (t, 0), (t, 3.2), (0, 3.2)], w=0.8)
    a_ = ANG_T
    k.poly([(t, 0), (t + ANG_LEG, 0), (t + ANG_LEG, a_), (t + a_, a_), (t + a_, ANG_LEG), (t, ANG_LEG)], w=1.1)
    k.dim(t + ANG_LEG, 0, t + ANG_LEG, ANG_LEG, -0.18, '2.00'); k.dim(t, 0, t + ANG_LEG, 0, -0.22, '2.00')
    k.line(t + ANG_GAUGE, -0.15, t + ANG_GAUGE, a_ + 0.15, w=0.4, dash=([2, 1], 0))
    k.text(-0.15, 2.4, 'S1', 6.5, 'r'); k.text(-1.2, 2.6, 'A1 SECTION', 6.5, 'l')
    lines = ['UPRIGHT LEG WELDED TO S1 OUTER FACE ALONG', 'S1 BOTTOM EDGE; FLAT LEG OUTBOARD ON BLOCK.',
             f'STARTS {ANG_S0:.2f} FROM INLET END OF S1 (CLEARS BLOCK EDGE);', 'STOPS SHORT OF FACE TO CLEAR NEXT DUCT.',
             f'2X DIA 0.438 HOLES ON {ANG_GAUGE:.3f} GAUGE FOR 3/8 WEDGE ANCHORS.']
    c.setFont('Helvetica-Bold', 8); c.drawString(13.4 * inch, 3.5 * inch, f'A1 BASE ANGLE  L2X2X3/16 X {ANG_LEN:.2f}  QTY 2')
    c.setFont('Helvetica', 7)
    for i, ln in enumerate(lines): c.drawString(13.4 * inch, (3.33 - 0.16 * i) * inch, ln)

def sheet3(c):
    frame(c, 'PW-12M WALL BRACKET - ASSEMBLY', 3, 4, 'SCALE 1:8.')
    # FRONT ELEVATION looking at wall outer face: X horiz, Z vert
    v = View(c, 4.6, 7.4, 1/8)
    v.line(-24, 0, 14, 0, w=0.6, dash=([6, 2, 1, 2], 0)); v.text(-23.5, 0.5, 'TOP OF BLOCK', 6.5)
    v.line(-24, -24, 14, -24, w=0.5, dash=([4, 3], 0)); v.text(-23.5, -23.5, 'COURSE JOINT', 6.5)
    v.poly([(BP_X0, BP_Z0), (BP_X1, BP_Z0), (BP_X1, BP_Z1), (BP_X0, BP_Z1)])
    v.poly([(BP_X0, SHELF_Z - tb), (BP_X1, SHELF_Z - tb), (BP_X1, SHELF_Z), (BP_X0, SHELF_Z)], w=1.0)
    for gx in G_X: v.poly([(gx - tb/2, BP_Z0), (gx + tb/2, BP_Z0), (gx + tb/2, SHELF_Z - tb), (gx - tb/2, SHELF_Z - tb)], w=0.8)
    for ax in ANC_X:
        for az in ANC_Z: v.slot(ax, az, 2.0, 0.5625, vertical=True, w=0.7)
    # blower phantom: housing, motor, outlet
    ph = ([2, 2], 0); R = 8.5; zc = Z_IN_FLOOR + HI_IN - R
    v.c.setStrokeColorRGB(0.35, 0.35, 0.35)
    v.poly([(-2.5, zc - R), (2.5, zc - R), (2.5, zc + R), (-2.5, zc + R)], w=0.6, dash=ph)
    v.poly([(-16.5, zc - 4.5), (-2.5, zc - 4.5), (-2.5, zc + 4.5), (-16.5, zc + 4.5)], w=0.6, dash=ph)
    v.c.setStrokeColorRGB(0, 0, 0)
    v.poly([(-FL_W/2, Z_IN_FLOOR - 2), (FL_W/2, Z_IN_FLOOR - 2), (FL_W/2, Z_IN_FLOOR + HI_IN + 2), (-FL_W/2, Z_IN_FLOOR + HI_IN + 2)], w=0.9)
    v.poly([(-W_IN_O/2, 0), (W_IN_O/2, 0), (W_IN_O/2, Z_IN_FLOOR - 2), (-W_IN_O/2, Z_IN_FLOOR - 2)], w=0.6)
    v.text(9.5, zc + 7, 'PW-12M (PHANTOM,', 6.5); v.text(9.5, zc + 5.9, 'APPROX. OUTLINE)', 6.5)
    v.text(4.6, Z_IN_FLOOR + HI_IN + 1.2, 'FL1', 6.5)
    v.dim(BP_X0, BP_Z0, BP_X1, BP_Z0, -0.75, f'{BP_X1 - BP_X0:.2f}')
    v.text(-22, Z_IN_FLOOR + 1, 'DUCT INLET FLOOR', 6.5)
    v.dim(BP_X0, BP_Z0, 0, BP_Z0, -0.35, f'{-BP_X0:.2f}'); v.dim(0, BP_Z0, BP_X1, BP_Z0, -0.35, f'{BP_X1:.2f}')
    v.line(0, BP_Z0 - 2, 0, Z_IN_FLOOR + HI_IN + 3, w=0.4, dash=([8, 2, 2, 2], 0)); v.text(0.4, Z_IN_FLOOR + HI_IN + 2.4, 'CL BLOWER OUTLET', 6.5)
    v.dim(BP_X1, 0, BP_X1, SHELF_Z, -0.3, f'{-SHELF_Z:.2f}'); v.dim(-FL_W/2, 0, -FL_W/2, Z_IN_FLOOR, 0.3, f'{Z_IN_FLOOR:.2f}')
    v.dim(BP_X1, SHELF_Z, BP_X1, BP_Z0, -0.3, f'{SHELF_Z - BP_Z0:.2f}')
    v.dim(ANC_X[0], BP_Z0, ANC_X[1], BP_Z0, -1.15, f'{ANC_X[1] - ANC_X[0]:.2f}'); v.dim(ANC_X[1], BP_Z0, ANC_X[2], BP_Z0, -1.15, f'{ANC_X[2] - ANC_X[1]:.2f}')
    v.text(-6, -33.6, 'ELEVATION - LOOKING AT OUTER WALL FACE', 9, 'c', True)
    # SIDE ELEVATION: Y horiz (wall face at 0, +Y outward to the LEFT on paper), Z vert
    s = View(c, 11.6, 7.4, 1/8)
    # wall (block) to the right: y from 0 to -24 drawn as +x on paper
    s.poly([(0, 0), (24, 0), (24, -30), (0, -30)], w=0.6); s.line(0, -24, 24, -24, w=0.4, dash=([4, 3], 0))
    s.text(12, -28, 'BLOCK (TOP COURSE)', 6.5, 'c')
    # duct on cap
    s.poly([(0, 0), (24, 0), (24, S1_H_OUT + t_top_v), (0, S1_H_IN + t_top_v)], w=0.9); s.text(12, 6.0, 'DUCT (S1)', 6.5, 'c')
    s.poly([(-tf, Z_IN_FLOOR - 2), (0, Z_IN_FLOOR - 2), (0, Z_IN_FLOOR + HI_IN + 2), (-tf, Z_IN_FLOOR + HI_IN + 2)], w=0.9)
    # bracket: back plate on face (paper x from -tb to 0), shelf extends to -SH_D, gusset
    s.poly([(-tb, BP_Z0), (0, BP_Z0), (0, BP_Z1), (-tb, BP_Z1)])
    s.poly([(-SH_D, SHELF_Z - tb), (-tb, SHELF_Z - tb), (-tb, SHELF_Z), (-SH_D, SHELF_Z)])
    s.poly([(-tb, SHELF_Z - tb), (-tb - G_H, SHELF_Z - tb), (-tb, BP_Z0)], w=0.8)
    for az in ANC_Z: s.line(-tb - 0.8, az, 3.25, az, w=1.2); s.text(3.6, az - 0.4, '1/2 WEDGE ANCHOR', 6)
    v2 = s; v2.c.setStrokeColorRGB(0.35, 0.35, 0.35)
    R = 8.5; zc = Z_IN_FLOOR + HI_IN - R; yc = -(tf + 0.6 + R)
    v2.c.setLineWidth(0.6); v2.c.setDash([2, 2], 0); v2.c.circle(*v2.p(yc, zc), R * v2.k * inch); v2.c.setDash([], 0)
    v2.poly([(yc, Z_IN_FLOOR), (-tf, Z_IN_FLOOR), (-tf, Z_IN_FLOOR + HI_IN), (yc, Z_IN_FLOOR + HI_IN)], w=0.6, dash=([2, 2], 0))
    v2.c.setStrokeColorRGB(0, 0, 0)
    s.dim(-SH_D, SHELF_Z, -tb, SHELF_Z, 0.35, f'{SH_D - tb:.2f}')
    s.dim(-SH_D, 0, -SH_D, SHELF_Z, -0.3, f'{-SHELF_Z:.2f} NOM.')
    s.dim(-SH_D, SHELF_Z, -SH_D, Z_IN_FLOOR, -0.75, f'{H_BASE:.2f} ASSUMED')
    s.dim(-tb - G_H, SHELF_Z - tb, -tb, SHELF_Z - tb, -1.95, f'{G_H:.2f}')
    s.leader(-tb - 5, BP_Z0 + 5, -22, -29, 'G1 GUSSET (2)')
    s.leader(-12, SHELF_Z, -26, SHELF_Z + 4, 'SH1 SHELF')
    s.leader(-tb / 2, BP_Z0 + 2, -14, -24, 'BP1 BACK PLATE')
    s.text(0, -33.5, 'SIDE ELEVATION (SECTION THRU WALL)', 9, 'c', True)
    rows = [[p, n, m, q, f'{w * q:.1f}'] for p, n, m, q, w in parts_br]
    rows.append(['', 'TOTAL PER BRACKET (APPROX.)', '', '', f'{sum(w * q for *_, q, w in parts_br):.1f}'])
    rows.append(['', 'HARDWARE (BY OTHERS): 6X 1/2 WEDGE ANCHOR', '', '', ''])
    table(c, 10.45, 2.95, ['PART', 'DESCRIPTION', 'MATERIAL', 'QTY', 'LB'], rows, [0.45, 2.85, 1.35, 0.4, 0.5])
    notes(c, 0.6, 3.0, 'NOTES', [
        '1. Design load 400 lb: 2 x 200 lb blower design weight (PW-12M shipping weight 135 lb).',
        '2. Welds: 1/4 fillet, all around at SH1-BP1 and G1-SH1/BP1. Weld both sides of SH1 at BP1.',
        '3. Shelf top is set so the bottom of the blower outlet meets the raised duct inlet floor',
        f'    ({Z_IN_FLOOR:.2f} above block). Shelf nominal {-SHELF_Z:.2f} below block top, assuming {H_BASE:.2f} from',
        '    blower base to outlet bottom: VERIFY with blower in hand. Slots give +/-0.72; shim to suit.',
        '4. Blower base holes in SH1: FIELD DRILL to match PW-12M base at install.',
        '5. Use at least 4 anchors (2 columns) each at least 6 in from any block end or joint.',
        '    Second module blower sits over a block joint: use the two left columns there.',
        '6. Finish: hot-dip galvanize, or prime + high-temp paint.',
        '7. Quantity: 2 per 8 ft burner, +1 per added 4 ft. Please quote 2 and 4.',
    ])

def sheet4(c):
    frame(c, 'PW-12M WALL BRACKET - PARTS', 4, 4, 'SCALE 1:4.')
    W = BP_X1 - BP_X0; H = BP_Z1 - BP_Z0
    v = View(c, 1.2, 5.6, 0.25)  # BP1: x from 0..W, z 0..H (bottom edge 0)
    v.poly([(0, 0), (W, 0), (W, H), (0, H)])
    for ax in ANC_X:
        for az in ANC_Z: v.slot(ax - BP_X0, az - BP_Z0, 2.0, 0.5625, vertical=True, w=0.7)
    v.line(0, SHELF_Z - BP_Z0, W, SHELF_Z - BP_Z0, w=0.4, dash=([4, 2], 0)); v.text(0.6, SHELF_Z - BP_Z0 + 0.5, 'TOP OF SH1', 6.5)
    for gx in G_X: v.line(gx - BP_X0, 0, gx - BP_X0, SHELF_Z - tb - BP_Z0, w=0.4, dash=([4, 2], 0))
    v.dim(0, H, W, H, 0.3, f'{W:.2f}'); v.dim(0, 0, 0, H, 0.35, f'{H:.2f}')
    v.dim(0, 0, ANC_X[0] - BP_X0, 0, -0.3, f'{ANC_X[0] - BP_X0:.2f}')
    v.dim(ANC_X[0] - BP_X0, 0, ANC_X[1] - BP_X0, 0, -0.3, f'{ANC_X[1] - ANC_X[0]:.2f}')
    v.dim(ANC_X[1] - BP_X0, 0, ANC_X[2] - BP_X0, 0, -0.3, f'{ANC_X[2] - ANC_X[1]:.2f}')
    v.dim(W, 0, W, ANC_Z[1] - BP_Z0, -0.3, f'{ANC_Z[1] - BP_Z0:.2f}'); v.dim(W, 0, W, ANC_Z[0] - BP_Z0, -0.75, f'{ANC_Z[0] - BP_Z0:.2f}')
    v.dim(W, 0, W, SHELF_Z - BP_Z0, -1.2, f'{SHELF_Z - BP_Z0:.2f}')
    v.dim(0, 0, -BP_X0, 0, -0.65, f'{-BP_X0:.2f} TO CL OUTLET')
    v.text(W / 2, -4.5, 'BP1 BACK PLATE  3/8 A36  QTY 1', 8.5, 'c', True)
    v.text(W / 2, -5.6, '6X SLOT 0.5625 X 2.00 VERTICAL (FOR 1/2 ANCHORS)', 7, 'c')
    v = View(c, 9.6, 4.6, 0.25)  # SH1
    v.poly([(0, 0), (W, 0), (W, SH_D), (0, SH_D)])
    v.dim(0, SH_D, W, SH_D, 0.3, f'{W:.2f}'); v.dim(W, 0, W, SH_D, -0.3, f'{SH_D:.2f}')
    v.line(-BP_X0, -1, -BP_X0, SH_D + 1, w=0.4, dash=([8, 2, 2, 2], 0)); v.text(-BP_X0 + 0.4, SH_D - 1.5, 'CL OUTLET', 6.5)
    v.text(W / 2, SH_D / 2, 'BLOWER BASE HOLES: FIELD DRILL', 7, 'c')
    v.text(W / 2, -2.4, 'BACK EDGE (WELDS TO BP1)', 6.5, 'c')
    v.text(W / 2, -4.5, 'SH1 SHELF PLATE  3/8 A36  QTY 1', 8.5, 'c', True)
    v = View(c, 5.9, 0.75, 0.2)  # G1
    gv = G_V
    pts = [(0, gv), (G_H, gv), (0, 0)]
    # clip corner at the back/top for weld clearance
    pts = [(0.75, gv), (G_H, gv), (0, 0), (0, gv - 0.75)]
    v.poly(pts)
    v.dim(0.75, gv, G_H, gv, 0.25, f'{G_H - 0.75:.2f}'); v.dim(0, 0, 0, gv - 0.75, 0.3, f'{gv - 0.75:.2f}')
    v.dim(0, gv, G_H, gv, 0.55, f'{G_H:.2f}'); v.dim(0, 0, 0, gv, 0.7, f'{gv:.3f}')
    v.text(G_H + 1.5, gv / 2, 'G1 GUSSET  3/8 A36  QTY 2  SCALE 1:5', 8.5, 'l', True)
    v.text(G_H + 1.5, gv / 2 - 1.6, '0.75 X 45 DEG CORNER CLIP FOR WELD CLEARANCE', 7, 'l')

def pdf():
    c = canvas.Canvas(os.path.join(OUT, 'ACB-shop-drawings-duct-bracket-revD.pdf'), pagesize=(PW, PH))
    c.setTitle('ACB duct and PW-12M bracket shop drawings, rev D'); c.setAuthor('D. Nachbar')
    for f in (sheet1, sheet2, sheet3, sheet4): f(c); c.showPage()
    c.save()

# ---------------- DXF ----------------
def dxf_part(name, polys=(), circles=(), slots=()):
    doc = ezdxf.new('R2010', setup=False); doc.units = ezdxf.units.IN; msp = doc.modelspace()
    doc.layers.add('CUT', color=7)
    for p in polys: msp.add_lwpolyline(p, close=True, dxfattribs={'layer': 'CUT'})
    for (x, y, r) in circles: msp.add_circle((x, y), r, dxfattribs={'layer': 'CUT'})
    for (x, y, l, h, vert) in slots:
        r = h / 2
        if not vert:
            pts = [(x - l/2 + r, y - r, 0, 0, 0), (x + l/2 - r, y - r, 0, 0, 1), (x + l/2 - r, y + r, 0, 0, 0), (x - l/2 + r, y + r, 0, 0, 1)]
        else:
            pts = [(x + r, y - l/2 + r, 0, 0, 0), (x + r, y + l/2 - r, 0, 0, 1), (x - r, y + l/2 - r, 0, 0, 0), (x - r, y - l/2 + r, 0, 0, 1)]
        msp.add_lwpolyline(pts, format='xyseb', close=True, dxfattribs={'layer': 'CUT'})
    doc.saveas(os.path.join(OUT, 'dxf', f'{name}.dxf'))

def dxfs():
    a, b = WI_IN / 2, WI_FACE / 2
    dxf_part('B1_bottom_12ga', [[(-a, 0), (a, 0), (b, bot_true), (-b, bot_true)]])
    a, b = W_IN_O / 2, W_FACE_O / 2
    dxf_part('T1_top_12ga', [[(-a, 0), (a, 0), (b, top_true), (-b, top_true)]])
    dxf_part('S1_side_12ga_qty2', [[(0, 0), (wall_len, 0), (wall_len, S1_H_OUT), (0, S1_H_IN)]])
    x0 = W_FACE_O / 2 - (N_SLOT - 1) * PITCH / 2
    dxf_part('F1_face_12ga', [[(0, 0), (W_FACE_O, 0), (W_FACE_O, F_H), (0, F_H)]],
             slots=[(x0 + i * PITCH, SLOT_Z, SL, SW, False) for i in range(N_SLOT)])
    dxf_part('FL1_flange_quarter', [[(-FL_W/2, -2), (FL_W/2, -2), (FL_W/2, HI_IN + 2), (-FL_W/2, HI_IN + 2)],
                                    [(-WI_IN/2, 0), (WI_IN/2, 0), (WI_IN/2, HI_IN), (-WI_IN/2, HI_IN)]],
             circles=[(x, z, 0.203) for x, z in FL_HOLES])
    W = BP_X1 - BP_X0; H = BP_Z1 - BP_Z0
    dxf_part('BP1_backplate_3-8', [[(0, 0), (W, 0), (W, H), (0, H)]],
             slots=[(ax - BP_X0, az - BP_Z0, 2.0, 0.5625, True) for ax in ANC_X for az in ANC_Z])
    dxf_part('SH1_shelf_3-8', [[(0, 0), (W, 0), (W, SH_D), (0, SH_D)]])
    dxf_part('G1_gusset_3-8_qty2', [[(0.75, G_V), (G_H, G_V), (0, 0), (0, G_V - 0.75)]])

if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'dxf'), exist_ok=True)
    pdf(); dxfs()
    print('wall_len', round(wall_len, 3), 'top_true', round(top_true, 3), 'W_IN_O', round(W_IN_O, 3), 'W_FACE_O', round(W_FACE_O, 3), 'F_H', round(F_H, 3))
    print('duct lb', round(sum(w * q for *_, q, w in parts_duct), 1), 'bracket lb', round(sum(w * q for *_, q, w in parts_br), 1))
