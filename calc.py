"""Works out a 40-tooth gear from its job.

The tooth size and count, width, hub and bore follow a gear on sale (KHK SS2.5-40J25).
The strengths below are calculated, not copied. README.md compares them with the maker's."""

import math, json

m, z, al, b, rho = 2.5, 40, math.radians(20), 25, 0.38
inv = lambda a: math.tan(a) - a
# job
P, n, Ka = 0.15, 100, 1.25
T = 9550 * P / n
Td = T * Ka


def geom(z):
    d = m * z
    return dict(d=d, da=d + 2 * m, df=d - 2.5 * m, db=d * math.cos(al))


def eps(z1, z2):
    a, bg = geom(z1), geom(z2)
    c = (a["d"] + bg["d"]) / 2
    return (
        math.sqrt(a["da"] ** 2 - a["db"] ** 2) / 2
        + math.sqrt(bg["da"] ** 2 - bg["db"] ** 2) / 2
        - c * math.sin(al)
    ) / (math.pi * m * math.cos(al))


def YFa(
    z,
):  # tooth shape factor, load at the tip, 30 degree tangent (ISO 6336-3 method C geometry, standard rack hf=1.25 rho=0.38)
    hf, rh = 1.25, rho
    E = math.pi / 4 - hf * math.tan(al) - (1 - math.sin(al)) * rh / math.cos(al)
    G = rh - hf
    H = 2 / z * (math.pi / 2 - E) - math.pi / 3
    t = math.pi / 6
    for _ in range(100):
        t = 2 * G / z * math.tan(t) - H
    s = z * math.sin(math.pi / 3 - t) + math.sqrt(3) * (G / math.cos(t) - rh)
    g = geom(z)
    aa = math.acos(g["db"] / g["da"])
    ga = (math.pi / 2) / z + inv(al) - inv(aa)
    afa = aa - ga
    h = 0.5 * (
        (math.cos(ga) - math.sin(ga) * math.tan(afa)) * g["da"] / m
        - z * math.cos(math.pi / 3 - t)
        - (G / math.cos(t) - rh)
    )
    return 6 * h * math.cos(afa) / (s * s * math.cos(al))


def bend(
    z,
):  # JGMA 401-01, maker's stated conditions: same-size mate, 100 rpm, steady load both ways (2/3), S45C 19 kgf/mm2, SF 1.2
    Ft = 19 * 2 / 3 * m * b / (YFa(z) / eps(z, z)) / 1.2
    return Ft * 9.80665 * m * z / 2 / 1000


g = geom(z)
k = 5
W = m * math.cos(al) * (math.pi * (k - 0.5) + z * inv(al))
Fp = (0.3 * math.sqrt(2 * 3.5) + 1.25 * math.sqrt(math.sqrt(50 * 125)) + 7) * 2**1.5
R = dict(
    T=T,
    Td=Td,
    **g,
    eps=eps(z, z),
    YF=YFa(z),
    bend=bend(z),
    bend72=bend(72),
    span=W,
    Fp=Fp,
    Fr=0.8 * Fp,
    key=2 * Td * 1000 / 25 / (3 * 37),
    centre=(40 + 72) * m / 2
)
if __name__ == "__main__":
    print(json.dumps({k: round(v, 3) for k, v in R.items()}, indent=1))
