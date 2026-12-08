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
- Root password was emailed by Hetzner at creation and is kept by Jonathan. No SSH key. Ubuntu 26.04 has no cron, so use systemd timers.

## Site structure
- One-page app in `index.html` (`<base href="/">`), routes by path (`/wins`, `/vehicle/<id>`…). Data lives in JS constants in index.html:
  VEHICLES, PREOWNED (one JSON line), RESULTS, WINS `{yr,t,who,d}`, SERVICES, NEWS, POHIST (pre-owned race history), LOCATIONS, LINEAGE, TESTIMONIALS, PAGES, PRODUCTS, PART_CATS (16), PARTS `{cat,name,brand,d,st,sku,price}` (st = in/order/quote/call), YT_VIDEOS.
- `setRoute()` keeps path URLs; nav links are `href="/x" onclick="go('x');return false"`.
- `livery-builder.html` is a separate page.
- **Pre-rendering:** `tools/prerender.py` (headless Chromium) writes `<route>/index.html` for every route (~127 pages), redirect stubs for old Shopify URLs (~76, meta refresh + JS), `sitemap.xml`, `robots.txt`, and `tools/redirects.csv` (for Cloudflare Bulk Redirects at go-live; /cart and /account → shop.brenthelindustries.com).
- Generated folders (`vehicle/`, `article/`, `parts/`, `pages/`, `products/`, `collections/` …) come from prerender. Edit `index.html`, not the generated files.

## Tools and GitHub Actions
The Actions do anything that needs the internet.
- `site-tasks.yml` runs on push to index.html, js/** or tools/*.py: `fetch_missing.py` (images missing from the old Netlify build), `preowned_sync.py` (pre-owned listings; strips seller phone/email lines), Playwright, `prerender.py`, then commits as github-actions[bot].
- `audit.yml` + `tools/audit_remote.py`: pull old sitemaps and check old URLs and external links.
- `compress-hero.yml`: hero video went from 72 MB to about 10 MB (720p, 24 fps, no audio).
- `import-netlify.yml`, `snapshot-old-site.yml`, `fetch-policies.yml`: one-time imports from Albert's Netlify build and the old Shopify site.
- Commit as `github-actions[bot]`. Never put a personal email address in workflow files.

## Forms and leads
- `js/hub-leads.js` posts every form to `HUB_LEAD_URL = https://brenthel-hub-test.web.app/api/lead` (test Hub). If that fails it falls back to email to info@brenthel.com. Switch to the live Hub at go-live.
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

## Phase: parts expansion (decided 12/7, after a Camburg comparison)
Goal: more small, repeat-buy race and builder parts next to the big-ticket arms, bodies and headers.
**No kits.** That means no vehicle bolt-on kits and no uniball, clevis, seal or rebuild, hardware or hand-brake kits. Sell individual parts only.
Add each to PARTS in index.html with `st:'call'` until Jonathan prices it. Then run prerender and check the parts pages on desktop and phone.
Camburg reference prices are in brackets (Dec 2026) and are for positioning only.
1. **Uniball parts (fab):**
   - uniballs (1", 1.25", 1.5") sold on their own;
   - hi-misalignment spacers by size (1"×5/8", 1"×3/4", 1.25"×5/8", 1.5"×3/4") [$25–50 pair];
   - uniball spacers;
   - more uniball cup sizes (1.25").
2. **4130 billet tube clamps (fab):** 3/4", 1", 1.625", 2" in .065/.083/.095/.120 wall [$25–40].
3. **Fender washers (fab):** colored, black/silver/red/blue/gold, in 10-packs; aluminum with 1/8" tab [$30–55].
4. **Weld-on brackets (fab):** billet shock mounts (1.5" 4130, pair) [$60], weld-on and bolt-on multi-purpose brackets [$10–12], link mounts.
5. **Limit straps (suspension)** [$36].
6. **Bump stops (suspension):** bump stops, bump cans (2.0" air, 2.5"), bolt-on clamp mounts [$40–165].
7. **Axle housing parts (driveline):**
   - caliper tabs for 3.50/4.00 housings with 12/13/14" rotors [$60–65];
   - billet Jamar caliper bracket set for 4.00 / 14" rotor [$450] (pairs with our Jamar rotor adapters);
   - housing vents (-8/-10 AN);
   - drain plug.
8. **Hub service parts (hubs):**
   - hub wrenches by series [$150–200];
   - hub seals;
   - front hub cover plates;
   - rear drive plates in more series.
9. **Shock service parts (shocks):** replacement rod ends (+1/+2/+3"), spring perches, slider and crossover nuts for the King shocks we sell [$70–225].
10. **Hydraulic hand brake (acc/brakes),** single unit, not a kit [$290 ref].
11. **Steering clevis bolts** sold individually by thread (M14–M22).

Later idea, not in this phase: a **rear-end builder** under Build & Price. It would be a step-by-step configurator (width, housing, hubs, axles, brakes, 3rd member, labor) that sends the build and total to the Hub as a lead, like Camburg's. Jonathan decides.

## Open / go-live checklist
1. Hub: merge and deploy `website-leads`, then change `HUB_LEAD_URL` to the live Hub.
2. Parts stock recount (statuses are best guesses from the xlsx).
3. Shopify: set up shop.brenthelindustries.com when Jonathan says, then shop CNAME `shops.myshopify.com` (DNS only).
4. Cloudflare at go-live:
   - point apex and www to 5.78.213.157 (proxied);
   - load `tools/redirects.csv` into Bulk Redirects;
   - add Worker routes `brenthelindustries.com/api/meta-event` and `/api/yt-feed`;
   - delete META_TEST_EVENT_CODE.
5. Server: add brenthelindustries.com + www to nginx `server_name`, issue the certificate, drop noindex and the test robots.txt. This needs server access.
6. Google Search Console: submit the sitemap. Shopify Google & YouTube app for Purchase, plus enhanced conversions.
7. Enom: confirm auto-renew (domain expires June 2027).
8. Hetzner: the Hetzner login in Chrome showed no servers in the project (both servers run fine). Check which login owns them.
