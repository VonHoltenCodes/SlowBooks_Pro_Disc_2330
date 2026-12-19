#!/usr/bin/env python3
"""Renders each concept page to a 1400 px PNG and puts the four on one sheet."""
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PX = 1400
pages = sorted(HERE.glob("[0-9]-*.html"))
only = sys.argv[1:]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for page in pages:
        if only and not any(o in page.name for o in only):
            continue
        pg = b.new_page(viewport={"width": PX, "height": PX}, device_scale_factor=1)
        pg.goto(page.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(400)
        bad = pg.evaluate("[...document.fonts].filter(f => f.status === 'error').map(f => f.family)")
        if bad:
            print("fonts not loaded:", bad)
        pg.screenshot(path=str(page.with_suffix(".png")), clip={"x": 0, "y": 0, "width": PX, "height": PX})
        pg.close()
        print("rendered", page.stem)
    b.close()

pngs = sorted(HERE.glob("[0-9]-*.png"))
if len(pngs) == 4:
    sheet = Image.new("RGB", (PX * 2, PX * 2), "#ffffff")
    for i, f in enumerate(pngs):
        sheet.paste(Image.open(f).convert("RGB"), ((i % 2) * PX, (i // 2) * PX))
    sheet.resize((PX, PX), Image.LANCZOS).save(HERE / "all-four.png")
    print("sheet done")
