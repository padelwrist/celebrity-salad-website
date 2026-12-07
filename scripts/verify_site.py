#!/usr/bin/env python3
"""Check canonical coverage, structure and local assets."""
import json
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
PUBLIC = Path(__file__).resolve().parents[1] / "public"
HOST = "https://celebrity-salad.com"
NS = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1=0; self.canonical=None; self.brand=False; self.robots=""
        self.links=[]; self.json_blocks=[]; self.active=False; self.parts=[]; self.missing_alt=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag=="h1": self.h1+=1
        if tag=="link" and attrs.get("rel")=="canonical": self.canonical=attrs.get("href")
        if tag=="meta" and attrs.get("name")=="celebrity-salad-brand": self.brand=attrs.get("content")=="plush-2026-12"
        if tag=="meta" and attrs.get("name")=="robots": self.robots=attrs.get("content","")
        if tag=="img" and "alt" not in attrs: self.missing_alt.append(attrs.get("src",""))
        for key in ("src","href"):
            if attrs.get(key,"").startswith("/") and not attrs[key].startswith("//"):
                self.links.append(urlsplit(attrs[key]).path)
        if tag=="script" and attrs.get("type")=="application/ld+json":
            self.active=True; self.parts=[]
    def handle_data(self,data):
        if self.active: self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=="script" and self.active:
            self.json_blocks.append(json.loads("".join(self.parts))); self.active=False
def main():
    found=set()
    for path in sorted(PUBLIC.rglob("index.html")):
        parser=Page(); parser.feed(path.read_text(encoding="utf-8"))
        rel=path.parent.relative_to(PUBLIC).as_posix()
        canonical=HOST+("/" if rel=="." else "/"+rel+"/")
        assert parser.canonical==canonical, f"Canonical mismatch: {path}"
        assert parser.h1==1 and parser.brand and "noindex" not in parser.robots.lower(), f"Page structure: {path}"
        assert parser.json_blocks and not parser.missing_alt, f"JSON-LD or image alt: {path}"
        for link in parser.links:
            local=PUBLIC/link.lstrip("/")
            assert local.is_file() or (local/"index.html").is_file(), f"Broken link: {path}: {link}"
        assert canonical not in found, f"Duplicate canonical: {canonical}"
        found.add(canonical)
    sitemap=[n.text for n in ET.parse(PUBLIC/"sitemap.xml").getroot().findall("s:url/s:loc",NS)]
    assert len(sitemap)==len(set(sitemap)) and set(sitemap)==found, "Sitemap coverage mismatch"
    print(f"Verified {len(found)} canonical pages, sitemap, H1, JSON-LD, local links and image alt.")
if __name__=="__main__": main()
