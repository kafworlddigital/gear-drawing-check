"""Draws the gear on one A3 sheet and writes gear.dxf."""

import ezdxf, math
from ezdxf.enums import TextEntityAlignment as A
from calc import R, g

d = ezdxf.new("R2013", setup=True)
d.units = 4
M = d.modelspace()
for n, c, lt, w in (
    ("OUT", 7, "CONTINUOUS", 50),
    ("THIN", 7, "CONTINUOUS", 18),
    ("CEN", 7, "CENTER", 18),
    ("HAT", 8, "CONTINUOUS", 13),
    ("DIM", 7, "CONTINUOUS", 18),
    ("TXT", 7, "CONTINUOUS", 18),
):
    d.layers.add(n, color=c, linetype=lt, lineweight=w)
d.header["$LTSCALE"] = 0.35
st = d.dimstyles.duplicate_entry("EZDXF", "G")
st.dxf.dimtxt = 3
st.dxf.dimasz = 2.6
st.dxf.dimblk = ""
st.dxf.dimexe = 1.2
st.dxf.dimexo = 1
st.dxf.dimgap = 0.9
st.dxf.dimscale = 1
st.dxf.dimlfac = 1
st.dxf.dimdec = 2
st.dxf.dimzin = 8
st.dxf.dimtad = 1
st.dxf.dimtih = 0
st.dxf.dimtoh = 0
st.dxf.dimtxsty = "OpenSans"
L = lambda a, b, l="OUT": M.add_line(a, b, {"layer": l})
C = lambda c, r, l="OUT": M.add_circle(c, r, {"layer": l})


def T(s, p, h=3, al=A.LEFT, l="TXT"):
    M.add_text(s, height=h, dxfattribs={"layer": l, "style": "OpenSans"}).set_placement(p, align=al)


def dim(p1, p2, base, ang=0, text="<>"):
    M.add_linear_dim(
        base=base, p1=p1, p2=p2, angle=ang, text=text, dimstyle="G", dxfattribs={"layer": "DIM"}
    ).render()


def lead(pts, s, h=3, left=False):
    M.add_leader(pts, dimstyle="G", dxfattribs={"layer": "DIM"})
    x, y = pts[-1]
    for i, t in enumerate(s if isinstance(s, list) else [s]):
        T(t, (x - 1 if left else x + 1, y - 1 - i * 4.3), h, A.RIGHT if left else A.LEFT)


def fcf(x, y, cells):  # tolerance frame
    for t, w in cells:
        M.add_lwpolyline(
            [(x, y), (x + w, y), (x + w, y + 6), (x, y + 6)],
            close=True,
            dxfattribs={"layer": "THIN"},
        )
        if t == "RUN":
            L((x + w / 2 - 1.6, y + 1.4), (x + w / 2 + 1.4, y + 4.6), "THIN")
            L((x + w / 2 + 1.4, y + 4.6), (x + w / 2 - 0.4, y + 3.9), "THIN")
            L((x + w / 2 + 1.4, y + 4.6), (x + w / 2 + 0.9, y + 2.8), "THIN")
        else:
            T(t, (x + w / 2, y + 1.6), 3, A.CENTER)
        x += w


# end view, hub side
c = (92, 178)
x0, y0 = c
C(c, 52.5)
an2 = math.asin(4 / 13.5)
M.add_arc(
    c,
    13.5,
    math.degrees(math.pi / 2 + an2),
    math.degrees(math.pi / 2 - an2) + 360,
    dxfattribs={"layer": "THIN"},
)
C(c, 50, "CEN")
C(c, 35)
ang = math.asin(4 / 12.5)
M.add_arc(
    c,
    12.5,
    math.degrees(math.pi / 2 + ang),
    math.degrees(math.pi / 2 - ang) + 360,
    dxfattribs={"layer": "OUT"},
)
yb = y0 + math.sqrt(12.5**2 - 16)
L((x0 - 4, yb), (x0 - 4, y0 + 15.8))
L((x0 + 4, yb), (x0 + 4, y0 + 15.8))
L((x0 - 4, y0 + 15.8), (x0 + 4, y0 + 15.8))
L((x0 - 58, y0), (x0 + 58, y0), "CEN")
L((x0, y0 - 58), (x0, y0 + 23), "CEN")
L((x0, y0 + 30), (x0, y0 + 60), "CEN")
for s in (1, -1):
    M.add_lwpolyline([(x0, y0 + s * 66), (x0, y0 + s * 60)], dxfattribs={"layer": "OUT"})
    M.add_leader(
        [(x0 + 9, y0 + s * 66), (x0, y0 + s * 66)], dimstyle="G", dxfattribs={"layer": "THIN"}
    )
    T("A", (x0 - 5, y0 + s * 66 - 1.5), 5, A.CENTER)
dim((x0 - 4, y0 + 15.8), (x0 + 4, y0 + 15.8), (x0, y0 + 24), 0, "8 JS9")
dim((x0, y0 - 12.5), (x0 + 4, y0 + 15.8), (x0 + 24, y0), 90, "28.3 +0.2/0")
T("END VIEW, hub side", (x0, 99), 4, A.CENTER)
# section A-A: looking along the arrows (left to right), hub comes out on the right. First angle puts this view on the right.
sx = 205
sy = y0
rf = g["df"] / 2
s1 = sx + 25
s2 = sx + 37


def sec(pts):
    M.add_lwpolyline(pts, close=True, dxfattribs={"layer": "OUT"})
    h = M.add_hatch(color=8, dxfattribs={"layer": "HAT"})
    h.set_pattern_fill("ANSI31", scale=0.9)
    h.paths.add_polyline_path(pts, is_closed=True)


sec([(s2, sy + 15.8), (s2 - 3.5, sy + 15.8), (s2 - 3.5, sy + 35), (s2, sy + 35)])
sec(
    [
        (s2 - 8.5, sy + 15.8),
        (sx, sy + 15.8),
        (sx, sy + rf),
        (s1, sy + rf),
        (s1, sy + 35),
        (s2 - 8.5, sy + 35),
    ]
)
sec(
    [
        (s2, sy - 13.5),
        (s2 - 1, sy - 12.5),
        (sx + 1, sy - 12.5),
        (sx, sy - 13.5),
        (sx, sy - rf),
        (s1, sy - rf),
        (s1, sy - 35),
        (s2, sy - 35),
    ]
)
for s in (1, -1):
    M.add_lwpolyline(
        [(s1, sy + s * rf), (s1, sy + s * 52.5), (sx, sy + s * 52.5), (sx, sy + s * rf)],
        dxfattribs={"layer": "OUT"},
    )
    L((sx - 3, sy + s * 50), (s1 + 3, sy + s * 50), "CEN")
L((sx, sy + yb - y0), (s2, sy + yb - y0))
L((sx, sy - 13.5), (sx, sy + 15.8))
L((s2, sy - 13.5), (s2, sy + 15.8))
L((sx + 1, sy - 12.5), (sx + 1, sy + yb - y0), "THIN")
L((s2 - 1, sy - 12.5), (s2 - 1, sy + yb - y0), "THIN")
L((s2 - 8.5, sy + 15.8), (s2 - 3.5, sy + 15.8), "THIN")
L((sx - 4, sy), (s2 + 4, sy), "CEN")
L((s2 - 6, sy + 13), (s2 - 6, sy + 40), "CEN")
for q in (3, 9):
    L((s2 - q, sy + 15.8), (s2 - q, sy + 35), "THIN")
dim((sx, sy - 52.5), (s2, sy - 35), (sx, sy - 72), 0, "37 0/-0.15")
dim((sx, sy - 52.5), (s1, sy - 52.5), (sx, sy - 62), 0, "25")
dim((s2 - 6, sy + 35), (s2, sy + 35), (sx, sy + 46), 0, "6")
dim((s2, sy - 35), (s2, sy + 35), (s2 + 22, sy), 90, "Ø70")
dim((sx, sy - 52.5), (sx, sy + 52.5), (sx - 24, sy), 90, "Ø105 0/-0.14")
dim((sx, sy - 50), (sx, sy + 50), (sx - 14, sy), 90, "(Ø100)")
dim((s2, sy - 12.5), (s2, sy + 12.5), (s2 + 11, sy), 90, "Ø25 H7")
lead([(s2 - 6, sy + 35), (s2 + 4, sy + 56), (s2 + 8, sy + 56)], ["M6 THRU", "to keyway"], 3)
ax = s2 + 11
L((ax, sy - 12.5), (ax, sy - 20), "THIN")
M.add_solid(
    [(ax - 1.4, sy - 14.7), (ax + 1.4, sy - 14.7), (ax, sy - 12.5)], dxfattribs={"layer": "THIN"}
)
M.add_lwpolyline(
    [(ax - 3, sy - 26), (ax + 3, sy - 26), (ax + 3, sy - 20), (ax - 3, sy - 20)],
    close=True,
    dxfattribs={"layer": "THIN"},
)
T("A", (ax, sy - 24.4), 3, A.CENTER)
fcf(sx - 34, sy + 60, [("RUN", 7), ("0.03", 12), ("A", 7)])
M.add_leader(
    [(sx, sy + 44), (sx - 4, sy + 63), (sx - 8, sy + 63)], dimstyle="G", dxfattribs={"layer": "DIM"}
)
T("SECTION A-A", (sx + 18, 99), 4, A.CENTER)
# gear data
tx, ty = 300, 282


def table(x, y, rows, ws, hd):
    T(hd, (x, y), 4)
    y -= 3
    for r in rows:
        L((x, y), (x + sum(ws), y), "THIN")
        xx = x
        for t, w in zip(r, ws):
            T(t, (xx + 0.8, y - 4.4), 2.7)
            xx += w
        y -= 6
    L((x, y), (x + sum(ws), y), "THIN")
    return y


y = table(
    tx,
    ty,
    [
        ("Module", "2.5"),
        ("Teeth", "40"),
        ("Pressure angle", "20°"),
        ("Tooth form", "Standard, no shift"),
        ("Root diameter", "93.75"),
        ("Span over 5 teeth", f"{R['span']:.3f} -0.07/-0.14"),
        ("Accuracy", "ISO 1328, grade 8"),
        ("Pitch, total Fp", "0.053"),
        ("Tooth run-out Fr", "0.043 to A"),
        ("Mates with", "72 teeth at 140 centres"),
    ],
    [42, 64],
    "GEAR DATA",
)
y = table(
    tx,
    y - 9,
    [
        ("Turns at", "100 rpm"),
        ("Carries", "0.15 kW, steady"),
        ("Design torque", "17.9 N·m (14.3 × 1.25)"),
        ("Tooth bending limit", "230 N·m"),
        ("Tooth wear limit", "24.9 N·m, maker’s figure"),
    ],
    [42, 64],
    "THE JOB",
)
T("NOTES", (tx, y - 9), 4)
for i, s in enumerate(
    [
        "1. S45C (C45), normalised, 167 to 194 HB. Mass 1.7 kg.",
        "2. Sizes in mm. Other sizes ISO 2768-mK.",
        "3. Ø25 H7 = 25.000 to 25.021. Shaft Ø25 h6.",
        "4. Key 8 × 7 to JIS B 1301. Keyway 8 JS9 = ±0.018.",
        "5. Keyway corners R0.2. Symmetrical to A within 0.04.",
        "6. Hole mouths 1 × 45°, both ends. Other edges 0.3.",
        "7. Bore and gear faces Ra 1.6. Teeth Ra 3.2.",
        "8. Accuracy: Fp to ISO 1328-1:1995, Fr to ISO 1328-2:1997.",
        "9. Black oxide finish.",
    ]
):
    T(s, (tx, y - 15 - i * 4.8), 2.7)
# title block
bx, by = 230, 12
M.add_lwpolyline(
    [(12, 12), (408, 12), (408, 290), (12, 290)], close=True, dxfattribs={"layer": "OUT"}
)
M.add_lwpolyline(
    [(bx, by), (408, by), (408, by + 40), (bx, by + 40)], close=True, dxfattribs={"layer": "OUT"}
)
L((355, by), (355, by + 40))
L((355, by + 20), (408, by + 20))
L((bx, by + 12), (355, by + 12))
T("SPUR GEAR, 40 TEETH", (bx + 4, by + 30), 6)
T("DRAFT FOR ENGINEER REVIEW. DO NOT MANUFACTURE.", (bx + 4, by + 22), 2.9)
T("KAF World Digital", (bx + 4, by + 16), 3.2)
T("Checked by: ____________  Approved by: ____________", (bx + 4, by + 4.5), 2.7)
T("KAF-DEMO-03, revision B", (357.5, by + 33), 2.9)
T("30 Dec 2026. A3, 1 of 1", (357.5, by + 25), 2.9)
T("Scale 1:1", (357.5, by + 13), 2.9)
qx = 375
qy = by + 6
M.add_lwpolyline(
    [(qx, qy - 2), (qx + 8, qy - 4), (qx + 8, qy + 4), (qx, qy + 2)],
    close=True,
    dxfattribs={"layer": "THIN"},
)
C((qx + 17, qy), 4, "THIN")
C((qx + 17, qy), 2, "THIN")
L((qx - 2, qy), (qx + 10, qy), "CEN")
L((qx + 11.5, qy), (qx + 22.5, qy), "CEN")
L((qx + 17, qy - 5.5), (qx + 17, qy + 5.5), "CEN")
d.saveas("gear.dxf")
