#!/usr/bin/env python3
"""Create web derivatives from authored assets; preserve the original files."""
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont
import json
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
