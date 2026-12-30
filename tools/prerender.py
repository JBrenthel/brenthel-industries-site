#!/usr/bin/env python3
"""Pre-render every page of the one-page site into its own crawlable URL.

Search engines see a real page at /wins, /vehicle/awd-trophy-truck, /listing/<id>, /article/<id> ...
with its own title, description, canonical link and structured data, instead of one index.html
whose content only appears after JavaScript runs.

How it works: serve the repo locally, open each route in headless Chromium, let the site's own
JavaScript render that page, then save the rendered document to <route>/index.html.
Also writes redirect pages for every old Shopify URL, sitemap.xml, robots.txt and
tools/redirects.csv (for Cloudflare Bulk Redirects at go-live).

Source of truth stays index.html. Re-run after any change (the Site tasks Action does this).
"""
from urllib.parse import unquote
import functools, http.server, json, os, re, shutil, socketserver, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://brenthel.com"
OUT_DIRS = ["privacy", "policies", "search", "cart", "account", "vehicles", "vehicle", "compare", "preowned", "listing", "wins", "services", "service",
            "media", "gallery", "news", "article", "about", "contact", "build", "shop", "product",
            "parts", "sponsors", "schedule", "pages", "products", "collections", "blogs"]

PAGES = {  # route -> (title, description)
    "vehicles": ("Race Vehicles — Trophy Trucks, 6100 Spec, AWD, Sand Cars",
                 "Brenthel Trophy Trucks, AWD Trophy Trucks, Gen 4 6100 Spec trucks, Luxury Prerunners and sand cars — engineered, built and raced in Perris, CA."),
    "compare": ("Compare Brenthel Vehicles", "Side-by-side specs and pricing for every Brenthel race vehicle: AWD and 2WD Trophy Trucks, 6100 Spec, Luxury Prerunner and sand cars."),
    "preowned": ("Pre-Owned Trophy Trucks & Race Vehicles For Sale",
                 "Brenthel-built Trophy Trucks, Spec trucks and sand cars for sale, with race history and prep records from the team that built them."),
    "wins": ("Wins, Championships & Race Results", "Every Brenthel podium since 2012 — Baja 1000, Baja 500, Mint 400, King of the Hammers, BITD and Legacy championships."),
    "services": ("Race Prep, Engineering, Machining & Fabrication Services",
                 "Race prep, CNC machining, fabrication, engineering, helicopter support and Arrive & Race programs from Brenthel Industries in Perris, CA."),
    "media": ("Media — Videos & Photos", "Brenthel Industries race videos, truck walkarounds and photo galleries."),
    "gallery": ("Photo Gallery", "Photos of Brenthel Trophy Trucks, the Perris shop and race days."),
    "news": ("News & Race Recaps", "Race recaps, announcements and stories from Brenthel Industries since 2013."),
    "about": ("About — From a 200 sq ft Garage to 55,000 sq ft",
              "Founded in 2004 by Jonathan and Jordan Brenthel. Every shop, every platform and the people behind Brenthel Industries."),
    "contact": ("Contact Brenthel Industries", "Talk to Brenthel Industries about a new build, a pre-owned truck, race prep or Arrive & Race. 2050 Trumble Rd, Perris, CA."),
    "build": ("Build Your Truck — Configurator & Pricing", "Configure a Brenthel race vehicle with live pricing and send the exact spec to our team."),
    "shop": ("Shop — Apparel & Gear", "Official Brenthel Industries apparel: race tees, hoodies, hats, stickers and koozies from the Perris, CA trophy truck shop."),
    "parts": ("Parts — Trophy Truck & Race Parts", "Trophy truck and race parts from Brenthel Industries: suspension, bodies, hubs, headers, fabrication parts, lighting and wheels."),
    "sponsors": ("Partners & Sponsors", "The partners and sponsors behind the Brenthel race program."),
    "schedule": ("Race Schedule", "The 2027 desert race calendar: SCORE, AORC and Legacy races Brenthel trucks run, from the Parker 400 and Mint 400 to the Baja 1000."),
    "privacy": ("Privacy Policy", "How Brenthel Industries collects, uses and protects your information, and your privacy choices."),
}
SUFFIX = " | Brenthel Industries"

# Old Shopify URLs -> new paths
OLD_PAGES = {
    "about-us": "/about", "testimonials": "/about", "contact": "/contact", "vehicles": "/vehicles",
    "compare-vehicles": "/compare", "pre-owned-vehicles": "/preowned", "wins": "/wins", "media": "/media",
    "services": "/services", "engineering": "/service/engineering", "machining": "/service/machining",
    "brenthel-updates": "/news", "build-sheet": "/build", "awd-tt-build-sheet": "/build",
    "2wd-tt-build-sheet": "/build", "2-seater-sand-car-build-sheet": "/build", "4-seat-sand-car-build-sheet": "/build",
    "tt-awd": "/vehicle/awd-trophy-truck", "2wd-tt": "/vehicle/2wd-trophy-truck", "gen-3-5-tt": "/vehicle/2wd-trophy-truck",
    "gen-3-5-6100-tt": "/vehicle/gen35-6100", "gen-4-tt": "/vehicle/gen4-6100", "luxury-prerunner": "/vehicle/luxury-prerunner",
    "gen-1-sandcar": "/vehicle/sandcar-2", "data-sharing-opt-out": "/privacy#choices",
}
OLD_BLOG = {  # old blog handle -> NEWS id
    "14-year-old-colton-brenthel-at-the-2026-mint-400": "colton-mint400-2026",
    "brenthel-industries-delivers-elite-performance-at-2026-score-san-felipe-250": "sanfelipe-2026",
    "brenthel-wins-the-baja-400": "baja400-2026",
    "colton-brenthel-makes-his-race-debut-%F0%9F%8F%81": "colton-debut-2026",
    "from-first-race-to-full-season-patrick-wieland-commits-to-brenthel-industries-for-2026-score-season": "wieland-2026",
    "gerard-lopez-enters-trophy-truck-racing-with-brenthel-industries": "gerard-lopez-2026",
}


def esc(t):
    return (str(t).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;"))


def clip(t, n=158):
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(t or ""))).strip()
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *a: None
    class Server(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
    httpd = Server(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


CLEAN_JS = r"""
([title, desc, canonical, ld]) => {
  // drop anything scripts injected at run time (pixel, gtag, chat widgets ...); keep the source markup
  document.querySelectorAll('script:not([data-o]),link:not([data-o]),style:not([data-o]),iframe:not([data-o])').forEach(e => {
    if (!e.closest('#liveryFrame')) e.remove();
  });
  document.querySelectorAll('[data-o]').forEach(e => e.removeAttribute('data-o'));
  const set = (sel, attr, val, make) => { let e = document.head.querySelector(sel); if (!e) { e = make(); document.head.appendChild(e); } e.setAttribute(attr, val); };
  document.title = title;
  set('meta[name="description"]', 'content', desc, () => Object.assign(document.createElement('meta'), {name: 'description'}));
  set('link[rel="canonical"]', 'href', canonical, () => Object.assign(document.createElement('link'), {rel: 'canonical'}));
  set('meta[property="og:title"]', 'content', title, () => { const m = document.createElement('meta'); m.setAttribute('property', 'og:title'); return m; });
  set('meta[property="og:description"]', 'content', desc, () => { const m = document.createElement('meta'); m.setAttribute('property', 'og:description'); return m; });
  set('meta[property="og:url"]', 'content', canonical, () => { const m = document.createElement('meta'); m.setAttribute('property', 'og:url'); return m; });
  document.querySelectorAll('script[data-prerender-ld]').forEach(e => e.remove());
  if (ld) { const s = document.createElement('script'); s.type = 'application/ld+json'; s.dataset.prerenderLd = '1'; s.textContent = ld; document.head.appendChild(s); }
  document.querySelectorAll('.rv:not([data-count])').forEach(e => e.classList.add('in'));
  // keep only the shown page's photos in the HTML; photos of hidden pages load when that page is opened
  const active = document.querySelector('.page.active');
  document.querySelectorAll('.media[data-img]').forEach(m => {
    m.removeAttribute('data-obs');
    if (active && active.contains(m)) return;
    m.querySelectorAll(':scope > img').forEach(i => i.remove());
    m.removeAttribute('data-done'); m.classList.remove('loaded');
  });
  document.querySelectorAll('img').forEach(i => { if (!(active && active.contains(i)) && !i.closest('header, nav, #preloader')) i.setAttribute('loading', 'lazy'); });
  const hv = document.getElementById('heroVideo'); if (hv) { hv.removeAttribute('src'); hv.pause && hv.pause(); }
  return '<!DOCTYPE html>\n' + document.documentElement.outerHTML;
}
"""

DATA_JS = r"""() => ({
  vehicles: VEHICLES.map(v => ({id: v.id, name: v.name, d: v.desc, img: v.img, price: v.price || ''})),
  listings: PREOWNED.map(x => ({id: x.id, t: x.t, price: x.price, sold: !!x.sold, img: x.img[0], lead: (typeof poLead === 'function') ? poLead(x) : ''})),
  news: NEWS.map(n => ({id: n.id, t: n.t, d: n.d, img: n.img, date: n.date, cat: n.cat})),
  services: SERVICES.map(s => ({id: s.id, t: s.t, d: s.d})),
  products: PRODUCTS.map(p => ({id: p.id, name: p.name, sub: p.sub || '', d: p.d, price: p.price, img: p.img[0]})),
})"""


def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    marked = re.sub(r"<(script|link|style|iframe)\b", r"<\1 data-o", src)
    for d in OUT_DIRS:
        shutil.rmtree(ROOT / d, ignore_errors=True)

    httpd = serve()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    routes = []  # (path, hash, title, desc, ld)
    with sync_playwright() as p:
        exe = os.environ.get("CHROME_PATH")
        browser = p.chromium.launch(**({"executable_path": exe} if exe else {}))
        ctx = browser.new_context(viewport={"width": 1366, "height": 900}, service_workers="block")

        def router(route):
            url = route.request.url
            if not url.startswith(base):
                return route.abort()
            path = url[len(base):].split("#")[0].split("?")[0]
            if path in ("/", "/index.html"):
                return route.fulfill(status=200, content_type="text/html; charset=utf-8", body=marked)
            return route.continue_()
        ctx.route("**/*", router)

        page = ctx.new_page()
        page.goto(base + "/", wait_until="load")
        data = page.evaluate(DATA_JS)
        page.close()

        org = {"@type": "Organization", "name": "Brenthel Industries", "url": SITE,
               "address": {"@type": "PostalAddress", "streetAddress": "2050 Trumble Rd", "addressLocality": "Perris",
                           "addressRegion": "CA", "postalCode": "92571", "addressCountry": "US"}}
        for k, (t, d) in PAGES.items():
            routes.append((f"/{k}", k, t + SUFFIX, d, None))
        for v in data["vehicles"]:
            ld = {"@context": "https://schema.org", "@type": "Product", "name": v["name"], "brand": {"@type": "Brand", "name": "Brenthel Industries"},
                  "description": clip(v["d"], 300), "image": f"{SITE}/{v['img']}", "url": f"{SITE}/vehicle/{v['id']}"}
            pm = re.search(r"\$(\d+(?:\.\d+)?)k", v.get("price") or "", re.I)
            if pm:
                ld["offers"] = {"@type": "Offer", "price": int(float(pm.group(1)) * 1000), "priceCurrency": "USD", "seller": org,
                                "availability": "https://schema.org/PreOrder" if v["id"] == "spec-truck-37" else "https://schema.org/InStock"}
            routes.append((f"/vehicle/{v['id']}", f"vehicle/{v['id']}", f"{v['name']}{SUFFIX}", clip(v["d"]), ld))
        for x in data["listings"]:
            price = f" — ${x['price']:,}" if x.get("price") and not x["sold"] else (" — Sold" if x["sold"] else "")
            ld = {"@context": "https://schema.org", "@type": "Product", "name": x["t"], "brand": {"@type": "Brand", "name": "Brenthel Industries"},
                  "image": f"{SITE}/{x['img']}", "url": f"{SITE}/listing/{x['id']}", "itemCondition": "https://schema.org/UsedCondition",
                  "description": clip(x["lead"] or x["t"], 300)}
            if x.get("price"):
                ld["offers"] = {"@type": "Offer", "price": x["price"], "priceCurrency": "USD", "seller": org,
                                "availability": "https://schema.org/SoldOut" if x["sold"] else "https://schema.org/InStock"}
            desc = clip(f"{x['t']}{price}. {x['lead']} Pre-owned from Brenthel Industries, with race history and prep records.")
            routes.append((f"/listing/{x['id']}", f"listing/{x['id']}", f"{x['t']}{price} | Brenthel Pre-Owned", desc, ld))
        for n in data["news"]:
            ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": n["t"][:110], "description": clip(n["d"], 300),
                  "image": f"{SITE}/{n['img']}", "publisher": org, "url": f"{SITE}/article/{n['id']}"}
            routes.append((f"/article/{n['id']}", f"article/{n['id']}", f"{n['t']}{SUFFIX}", clip(n["d"]), ld))
        for s_ in data["services"]:
            routes.append((f"/service/{s_['id']}", f"service/{s_['id']}", f"{s_['t']}{SUFFIX}", clip(s_["d"]), None))
        for pr in data["products"]:
            ld = {"@context": "https://schema.org", "@type": "Product", "name": pr["name"], "image": f"{SITE}/{pr['img']}",
                  "description": clip(pr["d"], 300), "brand": {"@type": "Brand", "name": "Brenthel"},
                  "offers": {"@type": "Offer", "price": pr["price"], "priceCurrency": "USD", "availability": "https://schema.org/InStock"}}
            routes.append((f"/product/{pr['id']}", f"product/{pr['id']}", f"{pr['name']}{(' — ' + pr['sub']) if pr.get('sub') and sum(x['name'] == pr['name'] for x in data['products']) > 1 else ''}{SUFFIX}", clip(pr["d"]), ld))

        made = []
        for path, h, title, desc, ld in routes:
            pg = ctx.new_page()
            pg.goto(f"{base}/#{h}", wait_until="load")
            pg.wait_for_timeout(250)
            html = pg.evaluate(CLEAN_JS, [title, desc, SITE + path, json.dumps(ld, ensure_ascii=False) if ld else ""])
            pg.close()
            out = ROOT / path.lstrip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html, encoding="utf-8")
            made.append(path)
        browser.close()
    httpd.shutdown()

    # Redirect pages for old Shopify URLs (static fallback; real 301s go in Cloudflare at go-live)
    listing_ids = {x["id"] for x in data["listings"]}
    redirects = {"/livery": "/livery-builder", "/collections/frontpage": "/", "/collections/pre-owned-vehicles": "/preowned", "/blogs/bi-blog": "/news",
                 "/collections/all": "/preowned", "/collections": "/preowned", "/search": "/", "/policies/privacy-policy": "/privacy",
                 "/cart": "/shop", "/account": "/shop", "/spec37": "/vehicle/spec-truck-37", "/pages/arrive-drive": "/services", "/pages/arrive-race": "/service/arrive-race"}
    # Bare folder addresses (Google probes them; nginx answers 403 for a folder with no index.html)
    redirects.update({"/vehicle": "/vehicles", "/listing": "/preowned", "/article": "/news", "/product": "/shop",
                      "/products": "/shop", "/service": "/services", "/blogs": "/news", "/pages": "/", "/policies": "/privacy"})
    for k, v in OLD_PAGES.items():
        redirects[f"/pages/{k}"] = v
    for k, v in OLD_BLOG.items():
        redirects[f"/blogs/bi-blog/{k}"] = f"/article/{v}"
    old_urls = (ROOT / ".old-site" / "urls.txt").read_text().split()
    for u in old_urls:
        m = re.match(r"https?://[^/]+(/products/([^/?#]+))", u)
        if m:
            redirects[m.group(1)] = f"/listing/{m.group(2)}" if m.group(2) in listing_ids else "/preowned"
    for old, new in redirects.items():
        stub = (f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Moved | Brenthel Industries</title>'
                f'<link rel="canonical" href="{SITE}{new}"><meta name="robots" content="noindex">'
                f'<meta http-equiv="refresh" content="0;url={new}"><script>location.replace("{new}"+location.search+location.hash)</script>'
                f'</head><body><p>This page moved to <a href="{new}">{SITE}{new}</a>.</p></body></html>')
        try:
            out = ROOT / unquote(old).lstrip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(stub, encoding="utf-8")
        except OSError as e:
            print("skip stub", old, e, file=sys.stderr)
    with open(ROOT / "tools" / "redirects.csv", "w") as f:
        f.write("source_url,target_url,status_code,preserve_query_string\n")
        for old, new in sorted(redirects.items()):
            # Shopify store goes offline at launch (Jonathan 12/8), so /cart and /account land on the site's shop page.
            tgt = f"{SITE}{new}"
            f.write(f"brenthelindustries.com{old},{tgt},301,TRUE\n")

    urls = ["/"] + made + ["/livery-builder", "/sandcar"]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"pre-rendered {len(made)} pages, {len(redirects)} old-URL redirects")


if __name__ == "__main__":
    main()
