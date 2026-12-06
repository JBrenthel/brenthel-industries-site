#!/usr/bin/env python3
"""Bring every old Shopify pre-owned listing and all its photos into the new site. Safe to re-run.

Reads .old-site/products.json (the snapshot), downloads every photo to images/preowned/<handle>-<n>.jpg
(max 1600 px, JPEG q80), sets each listing's photo list to all of them, and adds listings missing from
PREOWNED in index.html. Added listings are marked sold (decided 12/5: old listings show SOLD on images).
"""
import html, io, json, pathlib, re, sys, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
IDX = ROOT / 'index.html'
OUT = ROOT / 'images' / 'preowned'
from PIL import Image

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 brenthel-site-tasks'})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()

def save_jpg(data, dest):
    im = Image.open(io.BytesIO(data)); im = im.convert('RGB'); im.thumbnail((1600, 1600))
    im.save(dest, 'JPEG', quality=80, optimize=True, progressive=True)

def body_blocks(h):
    h = h or ''
    out = []
    for m in re.finditer(r'(?is)<(ul|ol)[^>]*>(.*?)</\1>|<(p|h[1-6]|div)[^>]*>(.*?)</\3>', h):
        if m.group(1):
            items = [clean(x) for x in re.findall(r'(?is)<li[^>]*>(.*?)</li>', m.group(2))]
            items = [x for x in items if x]
            if items: out.append({'li': items})
        else:
            t = clean(m.group(4))
            if t: out.append({'p': t})
    if not out:
        t = clean(h)
        if t: out.append({'p': t})
    # seller contact lines from the old listings; the listing page has its own contact button
    drop = re.compile(r'^(contact \w+|(text|call|email)\s*[–-].*|\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}|\S+\x40\S+)$', re.I)
    return [b for b in out if not ('p' in b and drop.match(b['p']))]

def clean(x):
    x = re.sub(r'(?i)<br\s*/?>', ' ', x or '')
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()

def find_array(s, name):
    i = s.index(f'const {name}=') + len(f'const {name}=')
    depth, j, ins, esc = 0, i, None, False
    for j in range(i, len(s)):
        c = s[j]
        if ins:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == ins: ins = None
            continue
        if c in '"\'`': ins = c; continue
        if c in '[{': depth += 1
        elif c in ']}':
            depth -= 1
            if depth == 0: return i, j + 1

def main():
    prods = json.loads((ROOT / '.old-site' / 'products.json').read_text())
    s = IDX.read_text()
    a, b = find_array(s, 'PREOWNED')
    po = json.loads(s[a:b])
    by = {x['id']: x for x in po}
    OUT.mkdir(parents=True, exist_ok=True)
    added = 0
    for p in prods:
        h = p['handle']
        imgs = []
        for n, im in enumerate(p.get('images', []), 1):
            dest = OUT / f'{h}-{n}.jpg'
            if not dest.exists():
                try: save_jpg(get(im['src']), dest); print('photo', dest.name)
                except Exception as e: print('miss', h, n, e); continue
            imgs.append(f'images/preowned/{h}-{n}.jpg')
        if h in by:
            if len(imgs) > len(by[h]['img']): by[h]['img'] = imgs
        else:
            title = re.sub(r'^\s*SOLD\s*[-–]?\s*', '', p['title']).strip()
            price = float(p['variants'][0]['price'] or 0)
            entry = {'id': h, 't': title, 'price': int(price) if price else None, 'obo': False, 'sold': True,
                     'img': imgs, 'body': body_blocks(p.get('body_html'))}
            po.append(entry); by[h] = entry; added += 1; print('added', h)
    s = s[:a] + json.dumps(po, ensure_ascii=False, separators=(',', ':')) + s[b:]
    IDX.write_text(s)
    print(f'{len(po)} listings ({added} added), {sum(len(x["img"]) for x in po)} photos')

if __name__ == '__main__':
    main()
