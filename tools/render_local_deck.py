"""Create a local slide preview with links to the exact teaching sections."""
from html import escape
import json
from pathlib import Path
import re

import fitz
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SLIDES = ROOT / "slides"
OUT = SLIDES / "preview"
OUT.mkdir(parents=True, exist_ok=True)
route = {entry["id"]: entry for entry in json.loads((ROOT / "route.json").read_text())}
source = (SLIDES / "slides.md").read_text()
sections = re.split(r"^---\s*$", source, flags=re.M)
titles = []
current = None
for section in sections:
    match = re.search(r"^material: ([a-z-]+)$", section, re.M)
    if match:
        current = route[match[1]]
        continue
    title = re.search(r"^# (.+)$", section, re.M)
    if title:
        titles.append((title[1], current))
        current = None

pages = []
with fitz.open(SLIDES / "llm-api-webinar.pdf") as deck:
    assert len(deck) == len(titles), "The PDF and source are from different exports"
    for i, (title, entry) in enumerate(titles, 1):
        pix = deck[i - 1].get_pixmap(matrix=fitz.Matrix(1.45, 1.45), alpha=False)
        image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        name = f"slide-{i:02}.webp"
        image.save(OUT / name, quality=90)
        target = "../../README.html" if not entry else f"../../{entry['view']}"
        label = "Материалы вебинара" if not entry else f"{entry['kind']} → {entry['title']}"
        target_file, _, anchor = target.partition("#")
        target_path = (OUT / target_file).resolve()
        assert target_path.is_file(), f"Missing local slide target: {target_path}"
        if anchor:
            markup = target_path.read_text(encoding="utf-8-sig")
            assert f'name="{anchor}"' in markup or f'id="{anchor}"' in markup, target
        pages.append(f'<section id="slide-{i}"><h2>{i}. {escape(title)}</h2>'
                     f'<img src="{name}" alt="{escape(title)}" loading="lazy">'
                     f'<p><a href="{escape(target)}">{escape(label)}</a></p></section>')

page = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Презентация: API языковых моделей</title>
<style>
:root{color-scheme:light dark;font:17px/1.5 system-ui,sans-serif}
main{max-width:1000px;margin:0 auto;padding:20px}
section{margin:42px 0}img{display:block;width:100%;height:auto;border-radius:8px}
a{text-underline-offset:3px}h2{font-size:1.25em}
</style></head><body><main>
<h1>API языковых моделей</h1>
<p><a href="../../README.html">Материалы вебинара</a> ·
<a href="../llm-api-webinar.pdf">PDF</a></p>
<p>Под слайдами — прямые ссылки на разделы блокнота и на команды демо.</p>
""" + "\n".join(pages) + "</main></body></html>"
(OUT / "index.html").write_text(page, encoding="utf-8-sig")
