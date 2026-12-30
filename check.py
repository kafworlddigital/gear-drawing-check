"""Independent check. Shares no code with draw.py or part.py: reads the finished DXF and STEP files and works from them.
usage: check.py [dxf] [step]"""

import sys, math, re, ezdxf, cadquery as cq, json

dxf = sys.argv[1] if len(sys.argv) > 1 else "gear.dxf"
stp = sys.argv[2] if len(sys.argv) > 2 else "gear.step"
s = cq.importers.importStep(stp).val()
bb = s.BoundingBox()
cyl = sorted(
    {
        round(f.Center().x * 0 + f._geomAdaptor().Cylinder().Radius(), 3)
        for f in s.Faces()
        if f.geomType() == "CYLINDER"
    }
)
zs = sorted(
    {
        round(f.Center().z, 3)
        for f in s.Faces()
        if f.geomType() == "PLANE" and abs(f.normalAt().z) > 0.999
    }
)
flat = [f for f in s.Faces() if f.geomType() == "PLANE" and abs(f.normalAt().z) < 0.01]
kw = [
    f for f in flat if abs(abs(f.Center().x) - 4) < 0.01 and f.Center().y > 9 and f.Center().y < 16
]
top = [
    f.Center().y
    for f in flat
    if abs(f.normalAt().y) > 0.999 and abs(f.Center().x) < 0.01 and 12.5 < f.Center().y < 20
]
hole = [
    f
    for f in s.Faces()
    if f.geomType() == "CYLINDER" and abs(f._geomAdaptor().Cylinder().Radius() - 2.5) < 0.01
]
verts = [math.hypot(v.X, v.Y) for v in s.Vertices()]
part = {
    "Ø105": 2 * max(verts),
    "Ø70": 2 * max(c for c in cyl),
    "Ø25": 2 * [c for c in cyl if 10 < c < 20][0],
    "25": zs[1] - zs[0],
    "37": zs[-1] - zs[0],
    "8": 2 * abs(kw[0].Center().x),
    "28.3": top[0] + 12.5,
    "6": zs[-1] - hole[0].Center().z,
}
M = ezdxf.readfile(dxf).modelspace()
fails = []
n = 0
seen = {}
for d in M.query("DIMENSION"):
    t = d.dxf.text
    meas = d.get_measurement()
    num = float(re.search(r"[\d.]+", t).group())
    if abs(meas - num) > 0.02:
        fails.append(f'"{t}" is drawn {meas:.2f} long')
    if t.startswith("("):
        n += 1
        seen["pitch"] = num
        continue
    key = next((k for k in part if float(k.strip("Ø")) == num and ("Ø" in k) == ("Ø" in t)), None)
    if key is None:
        fails.append(f'"{t}" matches nothing on the part')
        continue
    n += 1
    seen[key] = 1
    if abs(part[key] - num) > 0.03:
        fails.append(f'"{t}" but the part measures {part[key]:.2f}')
for k in part:
    if k not in seen:
        fails.append(f"{k} is missing from the drawing")
txt = " | ".join(t.dxf.text for t in M.query("TEXT"))
get = lambda lab: float(re.search(r"[\d.]+", txt.split(lab + " | ")[1]).group())
m, z, al = get("Module"), get("Teeth"), math.radians(get("Pressure angle"))
inv = math.tan(al) - al


def want(name, got, exp, tol):
    global n
    n += 1
    if abs(got - exp) > tol:
        fails.append(f"{name} says {got:g}, should be {exp:.3f}")


want("Pitch circle", seen.get("pitch", 0), m * z, 0.005)
want("Tip circle", part["Ø105"], m * (z + 2), 0.05)
want("Root diameter", get("Root diameter"), m * (z - 2.5), 0.005)
want(
    "Span over 5 teeth",
    get("Span over 5 teeth"),
    m * math.cos(al) * (math.pi * 4.5 + z * inv),
    0.002,
)
want(
    "Centre distance",
    float(re.search(r"at ([\d.]+) centres", txt).group(1)),
    m * (z + 72) / 2,
    0.005,
)
P, rpm = get("Carries"), get("Turns at")
T = 9550 * P / rpm * 1.25
want("Design torque", get("Design torque"), T, 0.05)
n += 2
if T > get("Tooth wear limit"):
    fails.append("The load is more than the teeth can carry without wearing")
if T > get("Tooth bending limit"):
    fails.append("The load would break the teeth")
F = 2 * T * 1000 / part["Ø25"]
p = F / (3 * 37)
n += 1
if p > 100:
    fails.append("The key is overloaded")
# added after the first round of planted faults: fits and limits are words, so they need their own rule
fits = {d.dxf.text for d in M.query("DIMENSION")}
n += 2
for w in ("Ø25 H7", "8 JS9"):
    if w not in fits:
        fails.append(f'The fit "{w}" is missing or changed')
n += 1
if not re.search(r"(^|\| )0\.03( \||$)", txt):
    fails.append("The run-out limit has no value")
want("Mass", float(re.search(r"Mass ([\d.]+) kg", txt).group(1)), s.Volume() * 7.85e-6, 0.06)
print(
    json.dumps(
        dict(
            checks=n,
            fails=fails,
            torque=round(T, 2),
            key_MPa=round(p, 1),
            mass=round(s.Volume() * 7.85e-6, 3),
        )
    )
)
sys.exit(1 if fails else 0)
