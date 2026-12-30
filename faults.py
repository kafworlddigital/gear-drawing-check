"""Puts ten mistakes into copies of the drawing, one at a time, and sees whether check.py notices."""

import ezdxf, subprocess, json, sys, tempfile, os


def run(f):
    return json.loads(
        subprocess.run([sys.executable, "check.py", f], capture_output=True, text=True)
        .stdout.strip()
        .splitlines()[-1]
    )


def dimt(a, b):
    def f(d):
        for q in d.modelspace().query("DIMENSION"):
            if q.dxf.text == a:
                q.dxf.text = b
                return
        raise Exception(a)

    return f


def txt(a, b):
    def f(d):
        for q in d.modelspace().query("TEXT"):
            if q.dxf.text == a:
                q.dxf.text = b
                return
        raise Exception(a)

    return f


def drop(a):
    def f(d):
        M = d.modelspace()
        q = [x for x in M.query("DIMENSION") if x.dxf.text == a][0]
        M.delete_entity(q)

    return f


F = [
    ("Hole drawn 1 mm too big", dimt("Ø25 H7", "Ø26 H7")),
    ("Gear width changed from 25 to 24", dimt("25", "24")),
    ("Slot for the key left without a size", drop("8 JS9")),
    ("Wrong tooth size (module 3)", txt("2.5", "3")),
    ("41 teeth in the table", txt("40", "41")),
    ("Tooth span off by 0.1 mm", txt("34.612 -0.07/-0.14", "34.512 -0.07/-0.14")),
    ("Load doubled, teeth now too weak", txt("0.15 kW, steady", "0.30 kW, steady")),
    (
        "Shafts 141 mm apart, so the gears don’t mesh",
        txt("72 teeth at 140 centres", "72 teeth at 141 centres"),
    ),
    ("Looser fit on the hole (H7 changed to H11)", dimt("Ø25 H7", "Ø25 H11")),
    ("Run-out limit rubbed out", txt("0.03", "")),
]
out = []
for n, f in F:
    d = ezdxf.readfile("gear.dxf")
    f(d)
    p = os.path.join(tempfile.gettempdir(), "fault.dxf")
    d.saveas(p)
    r = run(p)
    out.append((n, bool(r["fails"]), r["fails"][:1]))
    print(out[-1])
missed = [n for n, ok, _ in out if not ok]
print(f"{len(out)-len(missed)} of {len(out)} mistakes caught")
sys.exit(1 if missed else 0)
