#!/usr/bin/env python3
"""Renders each label page to the print size: a 2835 px PNG (120 mm at 600 dpi) and a PDF, in ../print/,
with a 900 px preview and a proof picture showing the safe-band circles."""
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "print"
OUT.mkdir(exist_ok=True)
PX, PAGE = 2835, 1400
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for page in sorted(HERE.glob("[0-9]-*.html")):
        pg = b.new_page(viewport={"width": PAGE, "height": PAGE}, device_scale_factor=PX / PAGE)
        pg.goto(page.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        png = OUT / f"{page.stem}-120mm.png"
        pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": PAGE, "height": PAGE})
        pg.close()
        im = Image.open(png).convert("RGB")
        assert im.size == (PX, PX), im.size
        im.save(png, dpi=(600, 600))
        im.save(OUT / f"{page.stem}-120mm.pdf", "PDF", resolution=600.0)
        prev = im.resize((900, 900), Image.LANCZOS)
        prev.save(OUT / f"{page.stem}-preview-900.png")
        d = ImageDraw.Draw(prev)
        s = 900 / 120.0
        for r, col in ((20.5, (255, 0, 255)), (22.5, (0, 255, 255)), (56.5, (0, 255, 255)), (59, (255, 0, 255))):
            d.ellipse((450 - r * s, 450 - r * s, 450 + r * s, 450 + r * s), outline=col, width=1)
        prev.save(OUT / f"{page.stem}-proof-guides.png")
        print("print file", page.stem, im.size)
    b.close()
