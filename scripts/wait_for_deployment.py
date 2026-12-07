#!/usr/bin/env python3
"""Check production before sending IndexNow notifications."""
import time
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
HOST = "https://celebrity-salad.com"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
def entries(xml):
    return {e.findtext("s:loc", namespaces=NS): e.findtext("s:lastmod", namespaces=NS)
            for e in ET.fromstring(xml).findall("s:url", NS)}
def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "CelebritySalad-ReleaseCheck/1.0", "Cache-Control": "no-cache"}), timeout=15) as response:
        if response.status != 200:
            raise RuntimeError(f"{url}: HTTP {response.status}")
        return response.read()
def main():
    expected = entries((ROOT / "public/sitemap.xml").read_bytes())
    marker = b'content="plush-2026-12"'
    for attempt in range(18):
        try:
            if entries(fetch(HOST + "/sitemap.xml")) != expected:
                raise RuntimeError("Production sitemap does not match release sitemap")
            for url in expected:
                path = ROOT / "public" / url.removeprefix(HOST).strip("/") / "index.html"
                if marker in path.read_bytes() and marker not in fetch(url):
                    raise RuntimeError(f"Brand release not yet deployed: {url}")
            print(f"Verified deployed sitemap and {len(expected)} canonical URLs")
            return
        except Exception as error:
            print(f"Release check {attempt + 1}/18: {error}", flush=True)
            if attempt < 17:
                time.sleep(20)
    raise SystemExit("Production not verified; indexing skipped")
if __name__ == "__main__":
    main()
