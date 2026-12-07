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
            # A style-only release must not pass on a previous HTML deployment.
            home = fetch(HOST + "/")
            if b"plush-brand.css?v=festive-growth-1" not in home or b"favicon.svg?v=plush-2" not in home:
                raise RuntimeError("Production navigation and favicon release not yet deployed")
            css = fetch(HOST + "/assets/plush-brand.css?v=festive-growth-1")
            if b"Centre the complete sample game card" not in css or b"#primary-navigation a[aria-current]" not in css:
                raise RuntimeError("Production shared stylesheet not yet deployed")
            favicon = fetch(HOST + "/favicon.svg?v=plush-2")
            if b"Celebrity Salad lettuce" not in favicon or b"<rect" in favicon:
                raise RuntimeError("Production transparent favicon not yet deployed")
            if b"festive-tools.js?v=2" not in home or b'Christmas starts with a little chaos' not in home:
                raise RuntimeError("Festive growth campaign not yet deployed")
            if b"data-festive-generator" not in fetch(HOST + "/christmas-celebrity-name-ideas/"):
                raise RuntimeError("Festive generator not yet deployed")
            print(f"Verified deployed sitemap and {len(expected)} canonical URLs; shared navigation, centred sample card and transparent favicon")
            return
        except Exception as error:
            print(f"Release check {attempt + 1}/18: {error}", flush=True)
            if attempt < 17:
                time.sleep(20)
    raise SystemExit("Production not verified; indexing skipped")
if __name__ == "__main__":
    main()
