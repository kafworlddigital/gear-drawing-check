"""Turns gear.dxf into gear.pdf and sheet.png."""

import ezdxf
from ezdxf.addons.drawing import Frontend, RenderContext, layout, pymupdf, config

d = ezdxf.readfile("gear.dxf")
b = pymupdf.PyMuPdfBackend()
cfg = config.Configuration(
    background_policy=config.BackgroundPolicy.WHITE,
    color_policy=config.ColorPolicy.BLACK,
    lineweight_scaling=1.0,
)
Frontend(RenderContext(d), b, config=cfg).draw_layout(d.modelspace())
pg = layout.Page(420, 297, layout.Units.mm, margins=layout.Margins.all(0))
s = layout.Settings(fit_page=False, scale=1)
open("gear.pdf", "wb").write(b.get_pdf_bytes(pg, settings=s))
import pymupdf

p = pymupdf.open("gear.pdf")[0]
p.get_pixmap(dpi=218, colorspace=pymupdf.csGRAY).save("sheet.png")
