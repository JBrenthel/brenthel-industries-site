#!/usr/bin/env python3
"""Download images index.html references but the repo is missing, from Albert's Netlify build."""
import re, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BASE = "https://brenthel-industries-redo.netlify.app/"
s = (ROOT / "index.html").read_text(encoding="utf-8")
consts = dict(re.findall(r"const (\w+)\s*=\s*'(images/[^']*/)'", s))
paths = set(re.findall(r"""(images/[A-Za-z0-9_./ -]+?\.(?:jpe?g|png|webp|gif|svg|mp4))""", s))
for var, prefix in consts.items():
    for f in re.findall(var + r"""\s*\+\s*'([^']+\.(?:jpe?g|png|webp|gif|svg))'""", s):
        paths.add(prefix + f)
got = miss = 0
for p in sorted(paths):
    out = ROOT / p
    if out.exists():
        continue
    try:
        req = urllib.request.Request(BASE + urllib.request.quote(p), headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        if data[:15].lower().startswith(b"<!doctype") or b"<html" in data[:200].lower():
            raise ValueError("html, not an image")
        out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(data); got += 1
    except Exception as e:
        miss += 1; print("missing:", p, e)
print(f"downloaded {got}, still missing {miss}")
