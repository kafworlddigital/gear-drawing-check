"""Builds the gear in 3D and writes gear.step."""

import cadquery as cq, math
from calc import al, g, inv, z

rb, ra, rf, r = g["db"] / 2, g["da"] / 2, g["df"] / 2, g["d"] / 2
th = (
    math.pi / 2 / z - 0.105 / 2 / r
)  # half tooth angle at pitch circle, thinned by the middle of the backlash allowance


def pol(R, a):
    return (R * math.cos(a), R * math.sin(a))


def half(R):
    return th + inv(al) - inv(math.acos(min(1, rb / R)))


rs = (
    [rb + (ra - rb) * (i / 14) ** 1.4 for i in range(15)]
    if rb > rf
    else [rf + (ra - rf) * i / 14 for i in range(15)]
)
pts = []
rf0 = max(rf, rb)
for i in range(z):
    c = 2 * math.pi * i / z
    pts += [pol(rf, c - half(rf0) - 0.35 * (math.pi / z - half(rf0)))]
    pts += (
        [pol(R, c - half(R)) for R in rs]
        + [pol(R, c + half(R)) for R in rs[::-1]]
        + [pol(rf, c + half(rf0) + 0.35 * (math.pi / z - half(rf0)))]
    )
p = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(25)
    .union(cq.Workplane("XY").circle(35).extrude(37))
)
p = p.cut(cq.Workplane("XY").circle(12.5).extrude(37)).cut(
    cq.Workplane("XY").center(0, (12.5 + 3.3) / 2).rect(8, 12.5 + 3.3).extrude(37)
)
for z0, d in ((0, 1), (37, -1)):
    p = p.cut(
        cq.Workplane(obj=cq.Solid.makeCone(13.5, 12.5, 1, cq.Vector(0, 0, z0), cq.Vector(0, 0, d)))
    )
p = p.cut(cq.Workplane("XZ", origin=(0, 40, 31)).circle(2.5).extrude(28))
s = p.solids().vals()[0]
bb = s.BoundingBox()
mass = s.Volume() * 7.85e-6
print(
    p.solids().size(),
    s.isValid(),
    "kg",
    round(mass, 3),
    [round(q, 2) for q in (bb.xlen, bb.ylen, bb.zlen)],
)
cq.exporters.export(cq.Workplane(obj=s), "gear.step")
