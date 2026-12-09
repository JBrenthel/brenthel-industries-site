#!/usr/bin/env python3
"""Audit helper that needs the internet (runs in GitHub Actions):
1) Pull every URL from the OLD live sites' sitemaps (Shopify) for both domains.
2) Check every external link used in both site repos.
Writes audit/old-urls-<domain>.txt and audit/external-links.tsv."""
import re, sys, urllib.request, concurrent.futures as cf, subprocess, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; BrenthelAudit/1.0)"}
OUT = pathlib.Path("audit"); OUT.mkdir(exist_ok=True)
def get(u, method="GET", timeout=25):
    req = urllib.request.Request(u, headers=UA, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.geturl(), (r.read() if method == "GET" else b"")
    except urllib.error.HTTPError as e:
        return e.code, u, b""
    except Exception as e:
        return 0, str(e)[:80], b""
def sitemap(url, seen=None):
    seen = seen or set(); urls = []
    st, _, body = get(url)
    if st != 200: print("sitemap fail", url, st); return urls
    locs = re.findall(rb"<loc>\s*([^<\s]+)\s*</loc>", body)
    for l in locs:
        l = l.decode().replace("&amp;", "&")
        if l.endswith(".xml") or "sitemap" in l.split("/")[-1]:
            if l not in seen: seen.add(l); urls += sitemap(l, seen)
        else: urls.append(l)
    return urls
for dom in ["brenthelindustries.com", "brentheltts.com"]:
    u = sitemap(f"https://{dom}/sitemap.xml")
    (OUT / f"old-urls-{dom}.txt").write_text("\n".join(sorted(set(u))) + "\n")
    print(dom, "old sitemap URLs:", len(set(u)))
    for x in sorted(set(u)): print("OLDURL", x)
# external links in both repos
links = set()
for repo in sys.argv[1:]:
    for p in pathlib.Path(repo).rglob("*.html"):
        if any(x in p.parts for x in (".git", ".old-site", "node_modules")): continue
        t = p.read_text(errors="ignore")
        for m in re.findall(r"""(?:href|src)=["'](https?://[^"'#\s]+)""", t): links.add(m)
    for p in list(pathlib.Path(repo).glob("*.js")) + list(pathlib.Path(repo).glob("js/*.js")):
        for m in re.findall(r"""https?://[A-Za-z0-9.-]+\.[a-z]{2,}[^\s"'`)<>\\]*""", p.read_text(errors="ignore")): links.add(m)
skip = ("googletagmanager", "facebook.com/tr", "connect.facebook.net", "fonts.googleapis", "fonts.gstatic", "schema.org", "w3.org", "localhost", "127.0.0.1", "brenthel-hub-test.web.app/api", "${")
links = sorted(l for l in links if not any(s in l for s in skip))
def chk(l):
    st, final, _ = get(l, "GET")
    return l, st, final
with cf.ThreadPoolExecutor(12) as ex: res = list(ex.map(chk, links))
with open(OUT / "external-links.tsv", "w") as f:
    for l, st, fin in res: f.write(f"{st}\t{l}\t{fin if fin != l else ''}\n")
bad = [r for r in res if r[1] not in (200,)]
print("external links:", len(res), "non-200:", len(bad))
for l, st, fin in bad: print("EXT", st, l, "->", fin)
