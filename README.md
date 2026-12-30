# Gear drawing check

[![Checks](https://github.com/kafworlddigital/gear-drawing-check/actions/workflows/check.yml/badge.svg)](https://github.com/kafworlddigital/gear-drawing-check/actions/workflows/check.yml)

Draws one steel gear, then checks the drawing against the 3D part and the job it has to do. After that it puts ten mistakes into copies of the drawing, to see whether the check notices.

> **Draft. No engineer has signed this drawing. Do not make the part from it.**

![The gear drawing: end view, section, gear data, the job and notes](example/sheet.png)

## Why it exists

An engineer turned down our AI's first two gearbox drawings. Both had passed our own checks, which only compared sizes with the 3D model. So we started again with a single gear, compared it with one you can buy, and tested the checker as well as the drawing.

The full story, with the gear and the rejected box in 3D: [kafworlddigital.com/lab/gearbox](https://kafworlddigital.com/lab/gearbox/)

## Our numbers against the maker's

The tooth size and count, the width, the hub and the hole follow the [KHK SS2.5-40J25](https://catalog.khkgears.us/item/spur-gears/spur-gears-ss/ss2-5-40j25). The rest is worked out in `calc.py`. KHK had no part in this.

| | Worked out here | Maker's page |
|---|---|---|
| Bending strength, 40 teeth | 230.5 N·m | 230 N·m |
| Bending strength, [72 teeth](https://catalog.khkgears.us/item/spur-gears/spur-gears-ss/ss2-5-72j32) | 469.2 N·m | 469 N·m |
| Mass, 40 teeth | 1.73 kg | 1.74 kg |

Maker's figures read on 30 December 2026.

## The ten mistakes

| Planted mistake | First run | Now |
|---|---|---|
| Hole drawn 1 mm too big | Caught | Caught |
| Gear width changed from 25 to 24 | Caught | Caught |
| Slot for the key left without a size | Caught | Caught |
| Wrong tooth size | Caught | Caught |
| 41 teeth in the table | Caught | Caught |
| Tooth span off by 0.1 mm | Caught | Caught |
| Load doubled, so the teeth are too weak | Caught | Caught |
| Shafts 141 mm apart, so the gears don't mesh | Caught | Caught |
| Looser fit on the hole | **Missed** | Caught |
| Run-out limit rubbed out | **Missed** | Caught |

We added rules for the two it missed. Catching these ten doesn't mean it would catch every mistake.

## Run it

Needs Python 3.13.

```sh
pip install -r requirements.txt
python part.py      # 3D gear: gear.step
python draw.py      # drawing: gear.dxf
python render.py    # gear.pdf and sheet.png
python check.py     # 22 checks
python faults.py    # the ten mistakes
```

`check.py` shares no code with the files that make the part and the drawing. It opens the finished DXF and STEP files and works from those. It is written for this gear, so another part needs its own rules.

## What we can't claim

- The tooth wear limit, 24.9 N·m, is the maker's figure. We couldn't confirm every factor needed to work it out ourselves.
- The hub run-out, the keyway's centring and the surface finish are our judgement. An engineer should look at those first.
- This is the gear only. Shafts, bearings and the box come next.

## Who made it

[KAF World Digital](https://kafworlddigital.com/), a London studio. Claude wrote the code and the drawing, under Keith Fleishman's direction.

[MIT licence](LICENSE). Spotted something wrong with the drawing? [Tell us](https://github.com/kafworlddigital/gear-drawing-check/issues).
