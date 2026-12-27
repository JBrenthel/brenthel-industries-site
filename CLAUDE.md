# Brenthel Industries website — handoff for Claude Code

Owner: Jonathan Brenthel. This repo is **only** the Brenthel Industries site (brenthelindustries.com).
The Trophy Truck School site (brentheltts.com, repo JBrenthel/brentheltts-site) is separate; don't touch it from here.
Moved from the claude.ai "Brenthel Sites" project on 12/7/2026.

## Goals
- Better SEO and speed than the old Shopify site; every old URL redirects; no lost data.
- Every form goes to the Brenthel Hub as a lead **and** emails info@brenthel.com.
- Shopify keeps only things for sale (parts, apparel), later at shop.brenthelindustries.com.
- Meta Pixel + Conversions API + Google Ads on every page.

## How it's published
- Source of truth: this repo, JBrenthel/brenthel-industries-site (public, no secrets ever).
- Hetzner Cloud server `brenthel-industries`, CPX11, Hillsboro OR, IP **5.78.213.157**, project "Jonathan Brenthel" (16489380), daily backups. Built by cloud-init (full file in the claude.ai project doc `brenthel-industries-server.md`).
- nginx serves `/srv/brenthel-industries`; `site-sync.timer` does fetch + hard reset to `origin/main` every 60 s. **Push to main = live on test.brenthelindustries.com in ~1 min.** Server has no write key.
- Status: https://test.brenthelindustries.com/server-status.txt (last pull + commit).
- Clean URLs: `try_files $uri $uri.html $uri/index.html =404`. Test host is noindex (nginx robots.txt + X-Robots-Tag).
- Root password was emailed by Hetzner at creation and is kept by Jonathan (Hetzner web console). Ubuntu 26.04 has no cron, so use systemd timers.
- **SSH (12/14): key-only.** `ssh root@5.78.213.157` works with the Claude Code PC key (`.claude/server/claude-code.pub`). Password logins over SSH are off (`/etc/ssh/sshd_config.d/10-brenthel-keys-only.conf`); ssh.socket enabled. No Hetzner firewall. Set up by `tools/ssh-setup.sh` (run from the web console). The web console still works with the root password as the backup way in. Note: the web console garbles `|` and `_`, so put multi-step commands in a script in this repo and run it by path.

## Site structure
- One-page app in `index.html` (`<base href="/">`), routes by path (`/wins`, `/vehicle/<id>`…). Data lives in JS constants in index.html:
  VEHICLES, PREOWNED (one JSON line), RESULTS, WINS `{yr,t,who,d}`, SERVICES, NEWS, POHIST (pre-owned race history), LOCATIONS, LINEAGE, TESTIMONIALS, PAGES, PRODUCTS, PART_CATS (16), PARTS `{cat,name,brand,d,st,sku,price}` (st = in/order/quote/call), YT_VIDEOS.
- `setRoute()` keeps path URLs; nav links are `href="/x" onclick="go('x');return false"`.
- `livery-builder.html` is a separate page.
- **Pre-rendering:** `tools/prerender.py` (headless Chromium) writes `<route>/index.html` for every route (~127 pages), redirect stubs for old Shopify URLs (~76, meta refresh + JS), `sitemap.xml`, `robots.txt`, and `tools/redirects.csv` (for Cloudflare Bulk Redirects at go-live; /cart and /account → /shop).
- Generated folders (`vehicle/`, `article/`, `parts/`, `pages/`, `products/`, `collections/` …) come from prerender. Edit `index.html`, not the generated files.

## Tools and GitHub Actions
The Actions do anything that needs the internet.
- `site-tasks.yml` runs on push to index.html, js/** or tools/*.py: `fetch_missing.py` (images missing from the old Netlify build), `preowned_sync.py` (pre-owned listings; strips seller phone/email lines), Playwright, `prerender.py`, then commits as github-actions[bot].
- `audit.yml` + `tools/audit_remote.py`: pull old sitemaps and check old URLs and external links.
- `compress-hero.yml`: hero video went from 72 MB to about 10 MB (720p, 24 fps, no audio).
- `import-netlify.yml`, `snapshot-old-site.yml`, `fetch-policies.yml`: one-time imports from Albert's Netlify build and the old Shopify site.
- Commit as `github-actions[bot]`. Never put a personal email address in workflow files.

## Forms and leads
- `js/hub-leads.js` posts every form to `HUB_LEAD_URL = https://hub.brenthel.com/api/lead` (live Hub since 12/13; `livery-builder.html` has its own copy). If that fails it falls back to email to info@brenthel.com. Switch to the live Hub at go-live.
- The Hub side is built by Jonathan (repo JBrenthel/brenthel-hub, branch `website-leads`, not merged or deployed yet). Body: `{site, type, program, interests[], name, email, phone, group_size, dates, message, build_recap, order_lines[], value, tracking{utm_*, fbclid, gclid, fbp, fbc, landing_page, page_url}, website(honeypot)}`. The Hub replies `{ok, eventId}`. CORS must allow brenthelindustries.com and test.brenthelindustries.com.
- Brian has nothing to do with the website, Hub or CRM.

## Tracking
- Meta Pixel **1429487529267438** ("Brenthel Industries" dataset, business portfolio 1005085086191284). Browser events: `js/meta-events-industries.js`.
- Server events: Cloudflare Worker **brenthelindustries-meta-event**, source `cloudflare/meta-event-worker.js`, route `test.brenthelindustries.com/api/meta-event`.
  - Vars: META_PIXEL_ID, SITE_URL, META_CAPI_TOKEN (**Secret**, set 12/7, business-level token shared with TTS), META_TEST_EVENT_CODE=TEST44487.
  - Meta's "Conversions API System User" was given the Industries dataset on 12/7. Test events were accepted.
- YouTube feed Worker **brenthelindustries-yt-feed** (`cloudflare/yt-feed-worker.js`), route `/api/yt-feed`, no keys.
- Google Ads AW-744962714 (account 784-003-0811), lead conversion label XETmCNSBjsYdEJr1nOMC, sent with the Hub's event id.
- Meta domain verification: Cloudflare TXT `facebook-domain-verification=2f3ckyy48sb49729jxf2ltvexta4sa` on the apex. **Verified 12/7. Keep it.**

## DNS (Cloudflare account "Jonathan@brenthel.com's Account"; registrar Enom, expires 2027-06-08)
- Nameservers ajay / maleah .ns.cloudflare.com (old Enom NS dns1-5.name-services.com, to undo). SSL Full (strict).
- Records:
  - @ A 23.227.38.65 + AAAA 2620:127:f00f:5:: (Shopify, DNS only)
  - www CNAME shops.myshopify.com (DNS only)
  - test A 5.78.213.157 (proxied)
  - Shopify Email DKIM 3lc/3lc2/3lc3._domainkey + mailer3lc CNAMEs (DNS only)
  - TXT google-site-verification + facebook-domain-verification
- No MX record: nothing receives mail @brenthelindustries.com. Use info@brenthel.com.

## Rules Jonathan set
- He logs in himself. Don't enter passwords, tokens or API keys anywhere. DNS changes, purchases and Meta or Shopify account changes need his OK first.
- No secrets in the repo or in chat.
- Don't switch Shopify to the shop subdomain until Jonathan says.
- Conner McMullen's Laughlin trucks are not Brenthel's; keep them off the site.
- Testimonials show first name + last initial.
- The header logo is `images/logo-trim.png` (34px desktop, 28px scrolled, 28/24 on phones). The outlined "EL" is the real design, not a crop. Re-check logos on desktop and phone after any header change.
- Emails: short, polite, asking rather than telling.

## Status (12/7)
- Live on test.brenthelindustries.com. Last audit (12/6) passed:
  - all 68 old sitemap URLs and 8 system paths redirect to pages that load;
  - 129 pages return 200; 667 images and 30 YouTube thumbnails load.
- Done:
  - Privacy Policy and "Your Privacy Choices" pages (ported from the old Shopify policy; Jonathan to review);
  - 130 parts from the parts xlsx;
  - pre-owned race history;
  - home page: latest bar, For Sale Now, testimonials;
  - shorter menu ("Build & Price ▾");
  - timeline with the 2026 season, Dakar 2014, Johnson Valley campus.

## Site check (12/9)
- Crawled all 129 pages locally (desktop + phones): all load, canonicals right, one H1 each, Pixel on every page, logo sizes match the rule.
- Fixed: Google Ads tag never configured (no `gtag()`/`config`, so lead conversions never fired); Instagram tiles on /media showed "images/ig-1.jpg" labels (now race photos); two school links that 404 before the cutover; Livery Builder requests now go to the Hub (they were only saved inside claude.ai); short meta descriptions; duplicate Desert tee titles.
- Old Shopify sitemap now lists 70 URLs; the only new one without a stub is `/agents.md` (a Shopify system file, no redirect needed).

## Speed (12/9)
- Lighthouse old vs new (before this fix): every new page downloaded ~25 MB (the old Shopify pages ~2-16 MB) because the photo loader fetched every photo on the whole site, pre-rendered pages had other pages' photos baked in, and the 7.7 MB hero video loaded on every page.
- Fix: photos load only when on screen (IntersectionObserver in `loadImages()`); prerender strips photos of hidden pages and marks their `<img>` lazy; runtime-built `<img>` are `loading="lazy"`; hero video starts after load, only on the home page, `images/hero-mobile.mp4` (432p, 2.4 MB) on phones; 32 oversized JPGs re-saved (max 1920 px, q78, same names). Result locally: 1.4-5.7 MB per page.
- When adding photos: keep them under ~400 KB and 1920 px wide.

## Hub switch (12/13)
- Forms on the site (and livery-builder.html) now post to the live Hub `https://hub.brenthel.com/api/lead`. Checked from GitHub: CORS preflight 204 for test., apex and www; 403 for other sites. The Hub knows the site as `brenthelindustries.com`.
- Test leads from test.brenthelindustries.com now land in the live Hub/CRM and email info@brenthel.com. Mark them as tests.
- **Update 12/13 evening:** the Hub now requires `site: 'brenthel.com'` (sent by `js/hub-leads.js` and `livery-builder.html`). CORS allows brenthel.com, www, test.brenthel.com, brenthelindustries.com and test.brenthelindustries.com. All 5 forms tested OK (emails to info@, jonathan@, jordan@, mark@). Newsletter signups send no email.

## Main domain becomes brenthel.com (12/13)
- The site will go live on **brenthel.com** (zone moved into "Jonathan@brenthel.com's Account", SSL Full (strict)); brenthelindustries.com will 301 to it. Canonicals, sitemap and robots now use `https://brenthel.com` (`SITE` in `tools/prerender.py`).
- Server: nginx `sites-available/brenthel.com` (enabled) serves `/srv/brenthel-industries` with a Cloudflare Origin cert in `/etc/ssl/brenthel/`; old Shopify URLs redirect via `/etc/nginx/brenthel-redirects.map`; `/cart`, `/checkout`, `/account/`, `/buy/`, `/customer_authentication` → `/shop`. Test: `bash /root/test-brenthel-nginx.sh` (107 old URLs).
- Old Shopify site archived on the server in `/srv/archive/brenthelindustries.com-shopify-2026-12-13/` (514 MB, all pages + product JSON).
- Workers routes `brenthel.com/api/meta-event` and `/api/yt-feed` added; at GO delete `META_TEST_EVENT_CODE` and set `SITE_URL` to `https://brenthel.com/`.

## Shopify checkout for merch (12/13, waiting on Shopify products)
- `index.html` has `SHOP_DOMAIN` and `SHOP_VARIANTS` next to PRODUCTS, **both empty for now**. Fill them when the 16 merch products exist in Shopify: `SHOP_VARIANTS = { 'tee-racetrucks': { S: 123, M: 124, ... }, 'sticker-icon': 456 }` (sized items by size S-3XL, one-size items as one id).
- When `SHOP_DOMAIN` is set and every cart line has a variant id, the cart shows **Checkout**: it fires Meta `InitiateCheckout` (cart value, USD) and sends the browser to `https://SHOP_DOMAIN/cart/<variant>:<qty>,...` (same pattern as the TTS site). Otherwise the cart keeps the order-request form (Hub lead + email to info@).
- `/cart` and `/account` still redirect to `/shop`.

## Phase: parts expansion (decided 12/7, after a Camburg comparison)
Goal: more small, repeat-buy race and builder parts next to the big-ticket arms, bodies and headers.
**No kits.** That means no vehicle bolt-on kits and no uniball, clevis, seal or rebuild, hardware or hand-brake kits. Sell individual parts only.
**Pricing on hold (Jonathan 12/8):** prices may be left off for now. Ask Jonathan before adding prices. The Camburg prices below are reference only. If he says go, add each line below to PARTS in index.html with `st:'order'` and the price shown. Lines marked *call* get `price:null, st:'call'`. Then run prerender and check the parts pages on desktop and phone. Prices were taken from camburg.com on 12/7/2026.

| cat | name | price |
|---|---|---|
| fab | Hi-Misalignment Spacers 1" x 5/8" (pair) | 25 |
| fab | Hi-Misalignment Spacers 1" x 5/8" Tall (pair) | 25 |
| fab | Hi-Misalignment Spacers 1" x 3/4" (pair) | 25 |
| fab | Hi-Misalignment Spacers 1.25" x 5/8" (pair) | 40 |
| fab | Hi-Misalignment Spacers 1.5" x 3/4" (pair) | 50 |
| fab | Uniball Spacers 9/16" ID (pair) | 28 |
| fab | Uniball 1" / 1.25" / 1.5" (each) | *call* |
| fab | Uniball Cups - 1.25" | *call* |
| fab | 4130 Billet Tube Clamp 3/4" x .065 | 25 |
| fab | 4130 Billet Tube Clamp 3/4" x .095 | 25 |
| fab | 4130 Billet Tube Clamp 1" x .083 | 26.50 |
| fab | 4130 Billet Tube Clamp 1.625" x .065 | 36.50 |
| fab | 4130 Billet Tube Clamp 1.625" x .095 | 36.50 |
| fab | 4130 Billet Tube Clamp 1.625" x .120 | 36.50 |
| fab | 4130 Billet Tube Clamp 2" x .095 | 40 |
| fab | 4130 Billet Tube Clamp 2" x .120 | 40 |
| fab | Fender Washers - 10 Pack (Black / Silver / Red / Blue / Gold) | 30 |
| fab | Aluminum Fender Washers w/ 1/8" Tab - 10 Pack (Black / Silver / Red / Blue / Gold) | 55 |
| fab | 1.5" 4130 Billet Shock Mounts (pair) | 60 |
| fab | Weld-on Large Double Multi-Purpose Bracket | 9.50 |
| fab | Bolt-on Large Double Multi-Purpose Bracket | 11.50 |
| suspension | Quad Wrapped Limit Strap | 36 |
| suspension | 2.0" Air Bump Can | 40 |
| suspension | 2.5 Bump Stop Can 5.7" | 80 |
| suspension | 2.5 Bump Stop Can 6.4" | 90 |
| suspension | 2.5 Bump Stop Can 9.1" | 90 |
| suspension | 2.5 Bolt-on Clamp Bump Stop Mount | 165 |
| driveline | Axle Housing Caliper Tabs 3.50 - 12" or 13" Rotor | 60 |
| driveline | Axle Housing Caliper Tabs 3.50 - 14" Rotor | 65 |
| driveline | Axle Housing Caliper Tabs 4.00 - 12" or 13" Rotor | 60 |
| driveline | Axle Housing Caliper Tabs 4.00 - 14" Rotor | 65 |
| driveline | Billet Jamar Caliper Bracket Set - 4.00 Housing, 14" Rotor | 450 |
| driveline | Axle Housing Vent -8 AN | 5.66 |
| driveline | Axle Housing Vent -10 AN | 7.61 |
| driveline | Axle Housing Drain Plug | 15 |
| hubs | Hub Wrench 2.25 | 150 |
| hubs | Hub Wrench 2.50 | 180 |
| hubs | Hub Wrench 3.25 (6x6.5) | 200 |
| hubs | Front Hub Cover Plate 2.25 | 120 |
| hubs | Rear Drive Plate 2.25 (4340HT) | 250 |
| hubs | Rear Drive Plate 2.50 (4340HT) | 250 |
| hubs | Rear Drive Plate 3.25 (4340HT) | 335 |
| hubs | Hub Seals (by series) | *call* |
| shocks | Shock Lower Rod End - Standard 2.5"L | 85 |
| shocks | Shock Lower Rod End +1" (3.5"L) | 100 |
| shocks | Shock Lower Rod End +2" (4.5"L) | 135 |
| shocks | Shock Lower Rod End +3" (5.5"L) | 165 |
| shocks | Coilover Upper Spring Perch | 160 |
| shocks | Coilover Lower Spring Perch | 95 |
| shocks | Coilover Spring Slider Crossover Nuts (2) | 70 |
| acc | Race Hydraulic Hand Brake (Black / Red / Gold) | 290 |
| steering | Steering Clevis Bolt M14 / M16 / M18 / M20 / M22 (each) | 66 |

Notes:
- Shock service parts: confirm they fit the King shocks we sell before marking them `in`. Until then use `st:'order'`.
- Camburg sells the hand brake and clevis bolts as "kits". Jonathan wants single parts, so list each as one unit.

Later idea, not in this phase: a **rear-end builder** under Build & Price. It would be a step-by-step configurator (width, housing, hubs, axles, brakes, 3rd member, labor) that sends the build and total to the Hub as a lead, like Camburg's. Jonathan decides.

## Launch readiness (reviewed 12/8) - superseded: site went live on brenthel.com 12/13 (see GO section below)
Jonathan 12/8: launch does not need Shopify checkout or parts sales. The old Shopify store sold only ~3 items in a few years, so it can go offline when the domain moves; the plan is to build something better here. Blockers 2, 3 and the parts content below are post-launch. /cart and /account now redirect to /shop on the site (prerender.py + redirects.csv), not to a shop subdomain. Launch needs blockers 1 and 4, the content OKs (privacy, pre-owned), and the should-fix list.
The site works on the test host. These block launching on brenthelindustries.com:

### Blockers (in this order)
1. **Lead capture.**
   - The Hub endpoint isn't deployed, so every form falls back to opening the visitor's email app: no saved lead, no Meta Lead, no Google conversion.
   - Fix: Jonathan merges and deploys `website-leads` in brenthel-hub, then switch `HUB_LEAD_URL` in `js/hub-leads.js` **and** `livery-builder.html` to the live Hub.
   - Check CORS for brenthelindustries.com.
2. **No online payment.**
   - The shop cart (16 PRODUCTS) and the parts pages only send an order or quote request. Nobody can pay on the site, and the old Shopify site took payment.
   - Decide with Jonathan:
     - (a) send cart checkout to Shopify cart permalinks on shop.brenthelindustries.com. Needs the Shopify variant id per product and size, the same pattern as the TTS site's `/cart/<variant>:<qty>` links. **Or**
     - (b) launch with order requests and add checkout after.
   - Parts priced `st:'in'/'order'` would also benefit from (a) once they exist in Shopify.
3. **Shopify subdomain first.**
   - Before DNS moves: add shop.brenthelindustries.com in Shopify, make it primary, add the Cloudflare CNAME `shop` → `shops.myshopify.com` (DNS only).
   - Otherwise checkout, order emails, /cart and /account break the moment the apex leaves Shopify.
   - Needs Jonathan's OK and the Industries Shopify admin.
4. **Server access for the real domain.**
   - nginx must answer brenthelindustries.com + www, get a Let's Encrypt certificate, and drop the test noindex header and robots.txt for those hosts.
   - The server has no SSH key and the Hetzner login in Chrome showed no servers. Jonathan has to find the Hetzner account that owns `brenthel-industries` (5.78.213.157), then use its web console.
   - Fallback: rebuild from cloud-init with an updated config (it re-creates everything).
5. **Content Jonathan must OK:**
   - Privacy Policy wording (ported from Shopify);
   - parts stock statuses (best guesses from the xlsx);
   - Camburg-priced parts (above);
   - pre-owned listings still for sale.

### Should fix before launch (not blockers)
- Add a real 404 page (nginx `error_page 404 /404.html`). Today a missing URL shows nginx's default page.
- Add Google Analytics 4. Only the Google Ads tag is on the site now. Cloudflare Web Analytics can be turned on for the zone too.
- Run Lighthouse (mobile + desktop) on home, a vehicle page, a parts page and a listing. Fix anything under ~90 for Performance or SEO.

### Launch-day steps (with Jonathan's OK at each DNS step)
1. Cloudflare: apex + www → 5.78.213.157 (proxied). Keep the Shopify Email DKIM, mailer, google and facebook TXT records.
2. Cloudflare Bulk Redirects: load `tools/redirects.csv`.
3. Workers: add routes `brenthelindustries.com/api/meta-event` and `brenthelindustries.com/api/yt-feed`. Delete META_TEST_EVENT_CODE.
4. Server: real-domain nginx block + certificate + no noindex.
5. Google Search Console: verify the domain (TXT already there), submit `sitemap.xml`, request indexing for the home page.
6. Shopify: nothing at launch. The old store goes offline. Purchase tracking comes with the future checkout.

### Checks after DNS moves (same day)
- Crawl every URL in sitemap.xml on the real domain: all 200, canonical = brenthelindustries.com, no noindex header.
- Every old Shopify URL (68 sitemap + system paths) 301s to a page that loads. Spot-check /products/…, /collections/…, /blogs/…, /cart, /account.
- Submit every form once (contact, Build & Price, parts request, shop order, newsletter):
  - the lead lands in the Hub with ad source;
  - an email arrives at info@brenthel.com;
  - Meta Test Events shows Lead (browser + server, same event id);
  - the Google Ads conversion fires.
- (Post-launch, once Shopify checkout exists) test order with a 100% discount code; Purchase shows in Meta and Google.
- Logos, header and menus on desktop and phone (iPhone + Android widths).
- SSL padlock on apex and www. www redirects to the apex.
- Images and YouTube feed load (`/api/yt-feed`). The hero video plays on phone.
- server-status.txt shows the latest commit.

### Other open items
- Parts stock recount.
- Enom: confirm auto-renew (domain expires June 2027).

## GO: live on brenthel.com (12/13, ~00:55 UTC 12/14)
- brenthel.com: `@ A 5.78.213.157` and `www CNAME brenthel.com`, both proxied; Always Use HTTPS on. brenthel.com and www were removed from the Industries Shopify store (its primary is now store.brenthelindustries.com, DNS "Invalid", unused).
- brenthelindustries.com: `@ A 5.78.213.157` proxied, `www CNAME brenthelindustries.com` proxied, AAAA (Shopify 2620:127:f00f:5::) deleted. Redirect Rule "brenthelindustries.com to brenthel.com": hosts apex + www → `concat("https://brenthel.com", http.request.uri.path)`, 301, query kept. test.brenthelindustries.com is not redirected.
- Meta Worker: META_TEST_EVENT_CODE deleted, SITE_URL = https://brenthel.com/. Events are now real data.
- Checked after GO: 129/129 pages 200, no noindex; 107 old Shopify URLs 301 to pages that load; SSL valid on all four hosts; /api/yt-feed 200; email records unchanged.
- Rollback: brenthel.com `@ A 23.227.38.65`, `www CNAME shops.myshopify.com` (DNS only) and re-add the domain in Shopify; brenthelindustries.com `@ A 23.227.38.65` + `AAAA 2620:127:f00f:5::`, `www CNAME shops.myshopify.com` (DNS only), disable the Redirect Rule.
- Post-launch check for Cowork: `docs/cowork-postlaunch-check.md` (live site, server audit, Search Console, Google Ads, Meta, domains, branch cleanup).
- **Cowork results 12/14: `docs/cowork-postlaunch-results-2026-12-14.md`** (Google Ads account cancelled, no Search Console property for brenthel.com, brenthel.com not verified in Meta, no Cloudflare alerts, `#` routes from the menu, key-only SSH set up, Luxury Prerunner gallery changes; the 6 LPXX#01 interior photos were added 12/14 as lux-blk-int-cab/seats/console/stitch/dash/wheel.jpg).

## Team feedback fixes (12/14)
- Parts: every `"st": "in"` set to `"order"` (shows "Made to order") until the inventory count is done (Jeff). Put real stock back after the count.
- Hero video: removed the second DNA Carpentry champagne shot (was at 51.9-54.9 s); `hero.mp4` 75 s, 7.9 MB; `hero-mobile.mp4` 2.6 MB. `?v=` on the video URLs in index.html busts the cache; bump it whenever the video changes.
- Wanted: a clip of Colton spraying champagne on the podium (Parker preferred, else Laughlin 2026 #8127) to go where the repeat was.

## Follow-ups from the Cowork results (12/14)
- `setRoute()` now writes clean paths (`/contact`, `/vehicle/<id>`, `/listing/<id>` …) for every pre-rendered route (`PRE_TOP` + vehicle/listing/product/service/article). Only routes with no pre-rendered file keep `/#…`: parts and shop categories, livery, bare vdetail. Old `/#contact` links still open the right page.
- Luxury Prerunner Max Power = 600 HP (from its own spec sheet: LS3 · 600 HP).
- `tools/server-audit.sh` reads nginx `server_name` with `grep -R` (sites-enabled holds symlinks).
- **Meta tracking fix:** `current()` in `js/meta-events-industries.js` now reads the route from the path (and the hash only when there is one). It used to read only the hash, so after the clean-URL change every view counted as "home" (PageView once, no ViewContent). Browser Lead now sends advanced matching (em/ph via `fbq('init', …)`; the Pixel hashes them). Script tags carry `?v=` for cache busting; bump it when these files change.
- **Uptime alert:** `.github/workflows/uptime.yml` checks brenthel.com, /vehicles, /contact, /api/yt-feed and the brenthelindustries.com 301 every 15 min. Two failures 1 min apart open a `site-down` issue (GitHub emails the repo owner); the issue closes itself when the site is back. GitHub pauses scheduled workflows after 60 days with no repo activity; re-enable it in Actions if that happens.
- Search Console: `sc-domain:brenthel.com` verified, sitemap accepted (129 pages). brenthelindustries.com property is waiting on its TXT record (Jonathan's OK), then Change of address.
- `tools/server-audit.sh` also reports ssh.socket, the keys-only drop-in and sshd root/password settings.
- **GA4 (prepared 12/14):** `window.GA4_ID` in index.html and livery-builder.html (empty = off). When set, gtag configs it (page views via GA4 enhanced measurement "browser history events", which catch `setRoute()`), and `brenthelGoogleLead()` also sends `generate_lead` with the Hub event id.
- **GA4 live (12/14):** account "Brenthel Industries" (420584851), property 569819952, stream "brenthel.com", Measurement ID **G-0X3DSTZJYJ** (`window.GA4_ID` in index.html and livery-builder.html). Page views come from enhanced measurement (history events catch `setRoute()` path changes). Form leads send `generate_lead` with the Hub event id as `transaction_id` (`brenthelGoogleLead()`; livery-builder.html sends it itself when opened on its own). `generate_lead` is a key event (Cowork 12/14). GA4 is linked to Search Console sc-domain:brenthel.com. Search Console change of address brenthelindustries.com → brenthel.com **confirmed** ("currently moving", started 12/15 UTC): keep the brenthelindustries.com 301s for good.
- **One address change per page view (12/14):** `go(page, anchor, route)` takes the final address as its 3rd argument. Detail and category openers (vehicle, listing, service, article, product, shop and parts categories) pass it instead of calling `setRoute()` after `go()`. Two quick `replaceState` calls made GA4 record the wrong page. Live check: Actions > "GA check" (`tools/ga_check.js`; input send_test_lead=yes submits one TEST contact form).

- **Phone (12/15):** main number **(949) 642-3003** (`tel:+19496423003`): contact page, footer, Organization JSON-LD `telephone`, Perris location card. The old (949) 566-8555 is gone.

## Albert's feedback (12/15)
- **Phone menu fix:** iOS Safari let the page pan sideways (overflow-x was only on body), exposing the parked menu/cart. Now `html`+`body` use `overflow-x:clip` (hidden fallback); closed `.menu` and `.cart` are `visibility:hidden`; opening the menu or cart adds `html.lock` (page can't scroll behind); `#menuOv` scrim closes the menu on tap; Esc closes menu and cart; burger has aria-expanded. Re-test on a real iPhone after menu or drawer changes.
- **No emoji / symbol-font icons:** one drawn line-icon set in `ICON` + `ico(name,size)` (next to SERVICES): compass, gear, wrench, heli, wheel, beam, pin, phone, mail, bag, play, insta. Service cards use `ic:'<name>'`; contact lines use inline SVGs from the same set. Keep → ↗ ▼ ✓ ← (normal UI cues). Don't add emoji or symbol characters as icons.
- Still open: the burger menu shows on every screen under 1430px (most laptops); consider the full menu bar from ~1100px.

## Privacy opt-out (12/15)
- `window.BR_OPTOUT` (set first thing in <head> of index.html and livery-builder.html) = browser Global Privacy Control signal, or localStorage `brenthel_ads_optout=1` (the "Opt out" button at /privacy#choices, which also deletes _fbp/_fbc/_gcl cookies and reloads).
- When opted out: Meta Pixel isn't loaded (`fbq` is a no-op), no `/api/meta-event` calls, no Google Ads config or conversion (consent mode ads denied), GA4 still counts visits and `generate_lead` without Google signals or ad personalization. Hub leads carry `tracking.ads_opt_out='1'` with no fbp/fbc/fbclid/gclid.
- Hub side (skip its Meta CAPI Lead when `ads_opt_out` is set): `docs/hub-privacy-optout.md`, for the Hub thread.
- Any new ad/marketing tag must check `window.BR_OPTOUT` first.

## Wheel sponsor: Raceline (12/14)
- Method Race Wheels → **Raceline Wheels** (https://racelinewheels.com/) as the wheel sponsor: sponsor strip + /sponsors (Premier Partners, text card until a logo file arrives), parts intro/search/brand list, wheels category, Build & Price includes, vehicle specs and the compare table ("17\" Raceline beadlocks").
- Left as Method on purpose: old race-report articles, pre-owned listing specs (those trucks run Method), and the 4 Method wheels in PARTS stock (MR103/MR207).
- `images/sponsors/logo-method.png` is now unused. Add a Raceline logo as `images/sponsors/logo-raceline.(svg|png)` when Jonathan has one.
- **12/17 menu + Gen 4 build:** full menu bar shows from 1100px (burger only ≤1099px); 1100–1279px uses tighter link spacing so it fits. Gen 4 · 6100 Spec TT is in Build & Price (base $545k, options copied from the Hub's MODELS gen4 list), with "Roller from $265k" shown low (rollerLow) and under the build total. Gen 3.5 price is $495k (the old site's build-tool base as of 12/7/2026).
- **12/17 Gen 3.5 in Build & Price:** base $495k, no add-ons on purpose (Jonathan: the truck will be archived soon). The Add-On Options section hides when a model has none. The old option list is in the 12/7 lead email (Mauricio Santett) if it's ever needed.
- **12/17 home hero:** buttons are **Meet the Trucks** (photo + spec panel: hover on desktop, tap on phones; cut-out thumbnails in `images/veh-thumb/<vehicle id>.webp`, made from the `images/<id>.png` cut-outs; add one when adding a vehicle) and **Trucks For Sale**. Build & Price stays in the header button and in the panel's footer. `fitHero()` sizes the hero so the ticker, latest results and stats row are visible on screens ≥761px wide; phones keep the full-height hero. The video and scrim sit in `.hero-media-clip` so the panel can hang below the hero.
- **12/17 header Vehicles menu:** on screens ≥1100px it shows the same photo cards as Meet the Trucks (full width under the bar, `.drop-veh`); the burger menu keeps the text list (`.drop-txt`). Both card grids are filled by `mtRender()` from VEHICLES (`[data-mt-grid]`).
- **12/17 Spec Truck 37 (new vehicle, from Jonathan's site kit):** `/vehicle/spec-truck-37`, NEW badge (`isNew`), stats 430 HP / 5,700 LB race weight (`wt`, shown when `mph` is empty; top speed TBD) / RACE. Build & Price base **$399k only** (Jonathan); launch price $349k for the first 3 trucks is in the page text, the home "New for 2027" section and the build note (`BUILD[id].note` → `#sumNote`). Option prices rounded up to whole dollars; the two wraps are pick-one (3rd addon field = group name). Wheels say generic "17\" beadlock wheels" (runs Method or Raceline); tires just "37\"", no DOT (Jonathan); no deposit wording. Build leads from it carry `program:'Spec 37'` + interest "Spec 37". `/spec37` redirects to the vehicle page (query kept for UTM links). Vehicle Product JSON-LD now has an Offer from the "Starting at $…k" price. Images: `images/spec-truck-37.jpg/.png`, `images/veh/spec37-*.jpg`, `images/veh-thumb/spec-truck-37.webp`. When top speed is known: set `mph` and move weight into the specs.
- **12/18 Jonathan:** truck specs, compare and Build & Price say generic "17\" beadlock wheels/beadlocks" (no Raceline or Method; sponsor list, parts catalog, pre-owned listings and old articles still name brands). Gen 4 engine is a **sealed LS3 535 tagged engine** (not Danzio P600); Gen 4 paddle shifting is standard, hydraulic jacks are NOT included. Spec Truck 37: billet upper arms, uprights and trailing arms are standard; no 50" top bar or actuated bar; Light package (two Rigid 30" bars + two Rigid Q-Series Pro) $3,500 add-on (same price as other trucks' light package; Rigid retail for those parts is ~$3,300).
- **12/21 Jordan's fixes:** vehicle cut-outs (`images/<id>.png`) had the white floor between the tires removed and `images/veh-thumb/*.webp` were rebuilt (`?v=20261221` on veh-thumb, VCUT and gen4 img). Gen 4 cut-out and photo mirrored to face right. Spec Truck 37 still faces left: mirroring would reverse its lettering, so it needs a right-facing render. Media page Best in the Desert set: the Vanguart studio rendering (`bitd-3.jpg`) was replaced by a real race photo (`bitd-4.jpg`).
- **12/21 Search Console 403:** Google probed bare folders (/vehicle/, /listing/, /article/, /products/, /blogs/, /pages/ …), which nginx answers 403 (folder, no index.html). prerender.py now writes redirect stubs there (/vehicle → /vehicles, /listing → /preowned, /article and /blogs → /news, /product(s) → /shop, /service → /services, /pages → /, /policies → /privacy). /images/ and /js/ stay 403 on purpose.

## Sand car landing page (12/27)
- `/sandcar` = `sandcar.html` (standalone, not part of the one-page app): ad landing page for the 2024 Brenthel 4-seat sand car ($295,000). Photo, price, Call/Email/Viewing buttons (Text goes to Mark's cell for now via TEXT_TO in sandcar.html: his RingCentral line can't text until SMS registration is approved; switch it back to +19495668556 then) plus a fixed bottom bar, 32s ad video (`images/sandcar/sandcar-ad.mp4`, plays when scrolled to), specs, 11 photos (`images/sandcar/`), "Schedule a viewing" form.
- Phone is Mark's sales line **(949) 566-8556** (same as RaceDezert and the ads). Email links prefill the car and the visitor's utm_source/utm_campaign so even those contacts show the ad source.
- Form → Hub via `window.brenthelPostLead` (exported from `js/hub-leads.js`): type "Sand car inquiry", program "Sand Car", interests ["Used Truck"], value 295000, message has timeline / payment / trade-in. Falls back to email like the other forms. Same tracking head block as index.html (Pixel, Google Ads, GA4, opt-out); fires ViewContent; tel/mailto/sms clicks fire Meta Contact.
- In `sitemap.xml` via `tools/prerender.py`. When the car sells: swap the page for a "Sold" note or redirect to /preowned, and stop the Meta campaign.
