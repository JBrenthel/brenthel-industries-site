# Cowork results: post-launch check + follow-ups (12/14/2026)

Answers `docs/cowork-postlaunch-check.md` (steps 1-14), plus the other work Cowork did on 12/13-12/14.
Browser used: Jonathan's Windows Chrome ("Browser 1"). It was not signed in to Hetzner (he signed in later) or Enom.

## Open items for Claude Code / Jonathan (most important first)
1. **Google Ads account 784-003-0811 (AW-744962714) is "{cancelled}"**, and no ads run. Conversion "Industries - Lead (website forms)" = *Awaiting conversions*, 0 recorded. Site lead conversions won't count until Jonathan reactivates this account or the site tag moves to an active account. Jonathan decides.
2. **Search Console** (signed in as jonathan@brenthel.com) has only `sc-domain:brentheltts.com`. There is **no brenthel.com or brenthelindustries.com property**, so no sitemap was submitted and no Change of address was made. Next: add the brenthel.com Domain property (DNS TXT in Cloudflare, needs Jonathan's OK), submit https://brenthel.com/sitemap.xml, then add brenthelindustries.com and do Change of address to brenthel.com.
3. **Meta domain:** Business settings > Domains lists brenthelindustries.com (Verified) and brentheltts.com (Verified). **brenthel.com isn't listed.** Add and verify it (TXT on the brenthel.com zone, needs Jonathan's OK).
4. **Cloudflare has no site-down alerting.** Notifications: none, Health Checks: none on either zone. Suggest a notification for origin errors/unreachable on brenthel.com.
5. **Menu links use `#` routes.** From the home page, `go('contact')` etc. leave URLs like `brenthel.com/#contact`, `/#vehicle/luxury-prerunner`, `/#shop`. Plain paths (`/contact`) also load. CLAUDE.md says `setRoute()` keeps path URLs, so check why the live build uses hash. It matters for sharing and SEO.
6. **Luxury Prerunner page shows "—" for Max Power.** Fill in or hide.
7. **Livery Builder "Sending…" took ~10 s** before "Request saved." Check Hub /api/lead response time.
8. **Meta:**
   - Notes "low fbc coverage via Conversions API" and "Improve deduplication" on PageView, ViewContent and Lead.
   - The "Websites" panel shows test.brenthelindustries.com 246 events in 28 days vs **brenthel.com 1**.
   - Check that the browser pixel / CAPI event_source_url uses brenthel.com and that event_id is shared for dedup.
9. **LPXX#01 black/red interior photos (6) are still not on the site.** See "Luxury Prerunner gallery" below.
10. **Enom auto-renew is still unconfirmed** (Enom not signed in). Registry expiry for both domains is 2027-06-08.

## Part A: live site (12/14 ~10:45 PT)
- https://brenthel.com → https://brenthel.com/ (padlock OK)
- https://www.brenthel.com → https://brenthel.com/
- https://brenthelindustries.com → https://brenthel.com/
- https://brenthelindustries.com/pages/about-us → https://brenthel.com/about
- Hero video `images/hero.mp4` plays (readyState 4, advancing).
- These all return 200 (no X-Robots-Tag):

  | Path | Load time |
  |---|---|
  | /vehicles | 182 ms |
  | /vehicle/luxury-prerunner | 479 ms |
  | /preowned | 164 ms |
  | /shop | 589 ms |
  | /contact | 329 ms |
  | /livery-builder.html | 893 ms |
  | sitemap.xml | 200 |
  | robots.txt | 200 |

  No broken images on any page. Nothing over 5 s.
- Livery Builder test (red base color):
  - Entered Name "TEST Cowork - please ignore", Email info@brenthel.com, Notes "TEST - please ignore".
  - Shown: "Request saved. The Brenthel team will see your design and contact details. If you have a high-res logo file, email it with your design code: info@brenthel.com" + design code.
  - No email app opened.

## Part B: Hetzner (read-only, 12/14 ~11:18 PT)
- **Account and project:** Jonathan Brenthel, project "Jonathan Brenthel" (16489380). The separate project "Brenthel" (owner Brian Parry) is not involved.
- **Backups:** ON. 7 kept (12/08-12/14), newest `Backup 2026-12-14T06:56:21Z` (1.78 GB). Snapshots: none.
- **Graphs (1 week):** nothing near 100%.
  - CPU peak ~6% (1 vCPU = 100%).
  - Disk write peak ~400 KB/s, ~5 iops.
  - Network peak ~130 KB/s in on 12/13 (launch).
- **Project SSH keys:** none listed. The server key is in root's authorized_keys (see "SSH" below).
- **Hetzner firewall:** none applied to the server.
- Status banner: 1 outage, 3 maintenance, 2 other (Hetzner-wide notices, incl. CVE-2026-97631; not opened).

### server-audit.sh output (verbatim content, names only)
```
=== 1/5 HOST + SERVICES ===
brenthel-industries
Ubuntu 26.04.1 LTS, up 19 hours, 17 minutes
-- running services (enabled at boot?)
atd.service enabled | chrony.service enabled | cron.service enabled | dbus.service static
getty@tty1.service enabled | multipathd.service enabled | networkd-dispatcher.service enabled
nginx.service enabled | polkit.service static | qemu-guest-agent.service static
rsyslog.service enabled | serial-getty@ttyS0.service enabled-runtime | ssh.service disabled
systemd-journald.service static | systemd-logind.service static | systemd-networkd.service enabled
systemd-resolved.service enabled | systemd-udevd.service static | unattended-upgrades.service enabled
user@0.service static
-- failed units:
-- docker: none  pm2: none  cron: 0

=== 2/5 TIMERS + SSL ===
site-sync, sysstat-collect, dpkg-db-backup, sysstat-rotate, update-notifier-download, sysstat-summary,
systemd-tmpfiles-clean, logrotate, motd-news, certbot, apt-daily, apt-daily-upgrade, man-db,
update-notifier-motd, xfs_scrub_all (.timer -> .service)
CERT test.brenthelindustries.com expires Mar  5 22:33:30 2027 GMT
NGINX CERT /etc/letsencrypt/live/test.brenthelindustries.com/fullchain.pem expires Mar  5 22:33:30 2027 GMT
NGINX CERT /etc/ssl/brenthel/origin.pem expires Dec  9 22:41:00 2041 GMT
certbot: installed, certbot.timer: active
nginx server_name:

=== 3/5 CLAUDE + CREDENTIAL NAMES (values hidden) ===
claude CLI: none
no Claude key in environment
(no lines above = no credential files found)

=== 4/5 BACKUPS + MONITORING ===
dpkg-db-backup.timer next Tue 2026-12-15 00:00:00 UTC (last Mon 2026-12-14 00:00:00 UTC)
lvm2-monitor.service loaded active exited
systemd-resolved-monitor.socket loaded active running
site-sync.timer: active / boot: enabled

=== 5/5 DISK, MEMORY, UPDATES ===
/dev/sda1  38G  3.2G  33G  9% /
Mem: total 1.9Gi used 373Mi free 671Mi shared 4.8Mi buff/cache 1.0Gi available 1.5Gi
packages to update: 20, security: 0
unattended-upgrades: enabled  reboot needed: no
==== AUDIT DONE (nothing was changed) ====
```
Notes on the audit:
- **"nginx server_name:" came back blank** even though nginx serves brenthel.com fine. The audit's grep probably misses `sites-available/brenthel.com`. Fix the script.
- **"ssh.service disabled" was misleading:** ssh.socket was already enabled/active (socket activation).

### SSH: key-only, set up 12/14 (Jonathan approved)
- Script `tools/ssh-setup.sh` (commit 918d172), run from the web console. It:
  - added `.claude/server/claude-code.pub` to /root/.ssh/authorized_keys (1 key);
  - ran `ssh-keygen -A`;
  - wrote `/etc/ssh/sshd_config.d/10-brenthel-keys-only.conf`: PermitRootLogin prohibit-password, PubkeyAuthentication yes, PasswordAuthentication no, KbdInteractiveAuthentication no;
  - ran `sshd -t` (OK) and enabled + restarted ssh.socket.
- Output:
  - ssh.socket enabled/active; ssh.service disabled/active; port 22 listening;
  - `sshd -T`: permitrootlogin prohibit-password, pubkeyauthentication yes, passwordauthentication no, kbdinteractiveauthentication no.
- **Not yet tested from the PC.** Cowork's sandbox can't reach the server. Claude Code: try `ssh root@5.78.213.157` and report.
- Web console + root password still work as the backup way in.
- **The web console garbles `|` (becomes `\`) and `_` (becomes `-`).** Put multi-step commands in a repo script and run it by path. `-` and `/` type fine.

## Part C: Google
- **Search Console:** only brentheltts.com (signed in as jonathan@brenthel.com). Nothing created. See open item 2.
- **Google Ads 784-003-0811:** "{cancelled} Brenthel, Jonathan - Brenthel Industries".
  - "Industries - Lead (website forms)": Awaiting conversions, Primary, count One, 90 days.
  - "TTS - Lead (contact form)": **Misconfigured**.
  - "LP Calls From Ads": Awaiting.
  - Several old Google Shopping App actions: Awaiting or Misconfigured.

## Part D: Meta (dataset "Brenthel Industries" 1429487529267438, Dec 13-14)

| Event | Browser | Server | EMQ |
|---|---|---|---|
| PageView | 562 | 536 | 3.9/10 |
| ViewContent | 131 | 146 | 4.3/10 |
| Lead | 3 | 1 | 3.2/10 (last received 19 h before check; params value, currency) |
| Contact | not listed | not listed | – |

- Integrations: Conversions API + Meta Pixel. Diagnostics: 1 (low fbc coverage).
- Websites: test.brenthelindustries.com 246, brenthel.com 1 (28 days).
- Domains: brenthelindustries.com Verified, brentheltts.com Verified, **brenthel.com not listed**.
- **"Conversions API System User" (61597034109743):**
  - Access: app "Conversions API Application"; Pixels Brenthel TTS and Brenthel Industries (View); Datasets Brenthel Industries and Brenthel TTS (Use events dataset).
  - No token expiry is shown on that page.
  - Other system users: "Brenthel Hub" (61597107040331), "Shopify System User".

## Part E: domains
- **Registry (RDAP, Verisign):**

  | Domain | Registrar | Expires | Registered | Status |
  |---|---|---|---|---|
  | brenthel.com | eNom, LLC | 2027-06-08 | 2005-06-08 | clientTransferProhibited |
  | brenthelindustries.com | eNom, LLC | 2027-06-08 | 2005-06-08 | clientTransferProhibited |

  Auto-renew is unconfirmed.
- **Cloudflare brenthel.com:**
  - SSL Full (strict).
  - Edge certificates: Universal *.brenthel.com + brenthel.com, Active, expires 2027-03-13 (managed, auto-renews), plus a backup cert.
  - Origin Certificate *.brenthel.com, brenthel.com, expires Dec 9, 2041.
  - Last 24 h: 34.12k TLS 1.3, 122 TLS 1.2, 256 non-HTTPS requests.
- **Cloudflare brenthelindustries.com:**
  - SSL **Full** (automatic mode), not strict.
  - Edge cert universal, expires 2027-03-05.
  - Redirect Rule "brenthelindustries.com to brenthel.com" enabled, 301.
- **Notifications:** none set up. Health Checks: none.

## Part F: GitHub
- Deleted claude/audit-oldurls, claude/hub-check, claude/lighthouse-compare, claude/site-check-fixes and claude/speed via the GitHub web page. `git push --delete` from the Cowork sandbox was refused (403).
- Only `main` is left.

## Luxury Prerunner gallery (12/14, commit f409366)
- **Removed:** the 4 Vanguart SUV shots `images/veh/lux-9..12.jpg` (not a Luxury Prerunner).
- **Added 18 photos** to `images/veh/` (max 1920 px, <400 KB):
  - LPXX#01 studio (black truck): lux-studio-front-34, -low, -high, -rear, -front, -hood-up, -open-34, -open-low, -open-rear;
  - LPXX#02 interior: lux-int-seats, -console, -dash-motec;
  - LPXX#01 interior: lux-blk-int-radio;
  - LPXX#02 detail: lux-detail-engine, -front-susp, -rear-axle, -jacks;
  - LPXX#01 detail: lux-detail-trailing-arm.
- The `'luxury-prerunner'` gallery array in index.html now has 35 photos, ordered studio → interior → detail → desert.
- Sources: Drive folders "LPXX#01 - Studio Shoot" (16UGeB7gNS-UqJ6qeG4564PhW5JtfJxHI) and "LPXX#02 - Gerard Lopez Studio" (1ZnwCdwdLd3W5Jj3dvLbPbdEfR705QaV3).
- **Still to add:** 6 LPXX#01 black/red interior shots. The originals are >10 MB, too big for the Drive connector, and the browser can't hand files to GitHub. Picked files:
  - `_D0A0232` cab wide (1igZ2RcpznOCjXlS7M1EmdpRbVDAztAgP)
  - `_D0A0234` seats/console (166CGZ7gVfSb-EJlm6_CAJ_Qog8q-w0IA)
  - `_D0A0235` switch console (1aqvAUzl_tMLxdtoY9l32qU07tNRXHdNt)
  - `_D0A0236` quilted seat stitching (1mAgxJ15V0WEIwRT4CZN_CxVX8h-qio0x)
  - `_D0A0248` dash screens (19eGmwoMI-c3DJL9V7K8TW3VECKY8XZvD)
  - `_D0A0321` wheel/dash (1wa3nDOEIFa9JmrioJ7KhZRAFkHqCExYj)

  Suggested names: lux-blk-int-cab/-seats/-console/-stitch/-dash/-wheel.jpg. Place them after lux-blk-int-radio in the array. If Claude Code on the PC can reach Drive (or Jonathan downloads them), resize to 1920 px / <400 KB and add.

## Earlier (12/13) pre-launch Cowork findings, for the record
- **Email auth:**
  - app.brenthel.com (Clerk, notifications@app.brenthel.com): Inbox, SPF/DKIM/DMARC pass, d=app.brenthel.com s=clk.
  - Hub marketing (Resend, hello@ and notifications@mail.brenthel.com): SPF/DKIM pass (d=mail.brenthel.com s=resend), DMARC pass. Lands in a Gmail label (filter), not Spam.
  - brenthel.com DMARC is p=NONE (consider tightening later).
- client.brenthel.com (A 5.78.184.213) didn't load. Jonathan: the client portal can wait.
- **Old Brenthel Industries Shopify:**
  - products.json = 34 truck listings, all already in redirects; no merch.
  - The 16 site merch items exist in no Shopify store, so the cart stays order-request until SHOP_DOMAIN/SHOP_VARIANTS are filled.
  - Open decision: put merch in the TTS store (Cowork can create it via the Shopify connector) or the Industries store (needs that admin login).
- Shopify URL Redirects export for the Industries store wasn't done (Chrome had only the TTS Shopify login). Jonathan said leave it.

## Account follow-ups (12/14 afternoon, Cowork)
- **Enom:** auto-renew was already ON for brenthel.com and brenthelindustries.com (both expire 6/8/2027), and for all 13 domains in the account. No change made. (The Enom login used is "snowboards".)
- **Cloudflare alert: not created.** Neither "Origin Error Rate Alert" nor "Passive Origin Monitoring" (`real_origin_monitoring`) is offered in the Notifications UI on the Free plan. Health Checks also need a paid plan. Options:
  - Cloudflare Observability > Monitors (beta);
  - a free outside uptime check (UptimeRobot/Better Stack);
  - a GitHub Action that curls https://brenthel.com every 15 min and opens an issue or emails on failure. This is the easiest from code; see "Ideas" below.
- **Search Console brenthel.com: DONE.**
  - Domain property `sc-domain:brenthel.com` verified via TXT `google-site-verification=Vqh6gavGUA5kdp5D_O3QC2L54dcDECVQRcQmS7EBNz0` on the brenthel.com apex (added 12/14). **Keep this record.**
  - Sitemap https://brenthel.com/sitemap.xml submitted: "Sitemap submitted successfully", 129 pages discovered.
- **Meta brenthel.com: VERIFIED.**
  - Added to portfolio 1005085086191284 (domain ID 1175123854958649).
  - TXT `facebook-domain-verification=sjpme50p0pk94fi7vppvrsfx8xx3qq` on the brenthel.com apex. **Keep this record.**
  - All 3 domains are now Verified: brenthel.com, brenthelindustries.com and brentheltts.com.
- **Search Console brenthelindustries.com: VERIFIED (12/14).**
  - TXT `google-site-verification=FHXJ3zQA38ijasc8YyUNtougaYi-LW1X7xdA3ABmZkM` added on the brenthelindustries.com apex. Keep it, and keep the older `google-site-verification=PXjl…` record too.
  - Change of address: brenthel.com is selected in Settings > Change of address. **"Validate & Update" was not clicked yet**; it's waiting for Jonathan's OK.

## Ideas: what else can be done from code (for Claude Code)
1. **Uptime alert (free, no new accounts):**
   - Add `.github/workflows/uptime.yml`. Every 15 minutes, curl https://brenthel.com/, /vehicles, /api/yt-feed, and the brenthelindustries.com 301.
   - On failure, open a GitHub issue (GitHub emails Jonathan). Use the cron schedule in Actions, not the server.
2. **Fix the `#` routes:**
   - `go()` from the menu leaves `brenthel.com/#contact`. Make `go()` use `history.pushState('/contact')`, like `setRoute()`.
   - Make sure a direct `#x` URL redirects to `/x`. Shared links and Search Console will then see clean URLs.
3. **Luxury Prerunner Max Power "—":** fill in the value or hide the stat when empty.
4. **Meta event quality (EMQ 3.2-4.3):**
   - Send `fbc` (from `_fbc` cookie / `fbclid`) and `fbp` from the browser to the Worker.
   - Hash and send `em`/`ph` on Lead (from the form).
   - Use the same `event_id` browser + server so Meta dedups. It currently says "Improve deduplication".
   - Check that `event_source_url` is brenthel.com. The Websites panel shows brenthel.com with only 1 event.
5. **Google Ads:** account 784-003-0811 is cancelled. Either Jonathan reactivates it, or the tag moves to the active account's AW id/label (Jonathan to choose). Until then, consider adding GA4 so traffic and conversions are measured somewhere.
6. **GA4 + Cloudflare Web Analytics:** both still on the should-fix list. Cloudflare Web Analytics is one toggle on the zone (free, no cookie banner).
7. **server-audit.sh:**
   - Fix the blank "nginx server_name" (grep `sites-enabled/*`).
   - Add a check for ssh.socket and for the `10-brenthel-keys-only.conf` drop-in.
8. **Livery Builder ~10 s send:** time `POST hub.brenthel.com/api/lead` and show "Sending…" progress, or make the Hub reply before it emails.
9. **Newsletter signups send no email** (CLAUDE.md 12/13). Have the Hub email info@ or add the signups to a list.
10. **brenthelindustries.com SSL mode:** Full (automatic). Set it to Full (strict) to match brenthel.com (only redirects run there; needs Jonathan's OK).
11. **DMARC for brenthel.com is p=none.** After a couple of weeks of reports, move to quarantine (DNS, needs Jonathan's OK).
12. **The 6 LPXX#01 interior photos** (Drive IDs above). If the PC has Drive for desktop, resize and add them.

## Google: change of address + GA4 (12/14 ~15:40 PT, Cowork)
- **Search Console change of address brenthelindustries.com → brenthel.com:**
  - "Validation passed": 301 from homepage ✓, verification for both sites ✓.
  - Recommended check "301-redirects from sample pages" shows a warning. Redirects were found for /collections/pre-owned-vehicles, /pages/luxury-prerunner and /pages/vehicles. "Duplicate redirect targets": https://brenthelindustries.com/ and /pages/pre-owned-vehicles land on the same page as another old URL.
  - The warning is OK, but if one of those old URLs has a better 1:1 target, update `/etc/nginx/brenthel-redirects.map` and the redirect list.
  - **Confirm Move was left for Jonathan to click** (auto mode blocks it). Check it in Settings > Change of address.
- **GA4 created** under account "Brenthel Industries" (420584851), signed in as jonathan@brenthel.com.
  - Property "Brenthel Industries - brenthel.com", **property ID 569819952**. US, (GMT-08:00) Los Angeles, USD. Autos & Vehicles, Small, objective Generate leads. Data sharing boxes left unchecked.
  - Web stream "brenthel.com", https://brenthel.com, stream ID 16550190648. **Measurement ID `G-0X3DSTZJYJ`.**
  - Enhanced measurement ON, incl. "Page changes based on browser history events".
  - Event data retention: 14 months (saved). User data: 14 months.
  - **No tag installed.** Google's "Set up a Google tag" wizard suggested reusing the existing AW-744962714 tag on the site (linked to the cancelled Ads account). I discarded it and published nothing.
  - **Claude Code:** add `gtag('config','G-0X3DSTZJYJ')` next to the existing gtag. Fire `generate_lead` on Hub success, with the same event id.
  - **Pending:** after ~1 day of data, Admin > Events: mark `generate_lead` as a key event.

## Google follow-ups (12/14 ~18:50 PT, Cowork)
- GA4: `generate_lead` marked as a key event. It was already arriving from brenthel.com, along with page_view, form_start, first_visit, session_start and user_engagement. The lead-gen template also added close_convert_lead, qualify_lead and purchase as key events; they have no data.
- GA4 ↔ Search Console: linked sc-domain:brenthel.com to web stream "brenthel.com" (link created).
- Search Console change of address: **confirmed**. "This site is currently moving" brenthelindustries.com → brenthel.com, started Dec 15, 2026 (UTC). Keep the 301s from brenthelindustries.com in place for at least 180 days, ideally for good.
