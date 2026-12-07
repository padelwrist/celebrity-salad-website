#!/usr/bin/env python3
"""Create web derivatives from authored assets; preserve the original files."""
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont
import json
import re
root = Path(__file__).resolve().parents[1] / "public/assets/plush"
out = root / "web"
out.mkdir(exist_ok=True)
report = []
for p in sorted(root.iterdir()):
    if p.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        continue
    with Image.open(p) as original:
        image = original.convert("RGBA" if "A" in original.getbands() else "RGB")
        limit = 720 if p.stem == "wordmark" else 1200 if p.stem == "family" else 640
        image.thumbnail((limit, limit), Image.Resampling.LANCZOS)
        target = out / (p.stem + ".webp")
        image.save(target, "WEBP", quality=88 if p.stem == "wordmark" else 85, method=6)
        report.append({"source":p.name,"original":p.stat().st_size,"web":target.stat().st_size,"dimensions":list(image.size)})
font = TTFont(root / "Inter.ttf")
font.flavor = "woff2"
font.save(out / "Inter.woff2")
report.append({"source":"Inter.ttf","original":(root/"Inter.ttf").stat().st_size,"web":(out/"Inter.woff2").stat().st_size})
print(json.dumps(report, indent=2))
print("Original bytes:",sum(r["original"] for r in report),"Optimised bytes:",sum(r["web"] for r in report))

# All visible images use the compressed derivatives, while social cards and
# structured-data images retain their original interoperable formats.
sizes = {Path(r["source"]).stem: r["dimensions"] for r in report if "dimensions" in r}
public = root.parents[1]
def update_image(match):
    tag = match.group(0)
    m = re.search(r'src="/assets/plush/(?:web/)?([^"/]+)\.(?:png|jpg|jpeg|webp)"', tag)
    if not m or m[1] not in sizes:
        return tag
    tag = tag[:m.start()] + 'src="/assets/plush/web/' + m[1] + '.webp"' + tag[m.end():]
    width, height = sizes[m[1]]
    if not re.search(r'\bwidth="', tag):
        tag = tag[:-1] + f' width="{width}"' + tag[-1:]
    if not re.search(r'\bheight="', tag):
        tag = tag[:-1] + f' height="{height}"' + tag[-1:]
    return tag
for p in public.rglob("*.html"):
    html = p.read_text(encoding="utf-8")
    updated = re.sub(r'<img\b[^>]*>', update_image, html)
    if updated != html:
        p.write_text(updated, encoding="utf-8")
