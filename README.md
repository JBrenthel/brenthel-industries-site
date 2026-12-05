# Brenthel Industries site

Static site served by nginx on the brenthel-industries server (Hetzner). The server pulls this repo every
minute; anything on main goes live on test.brenthelindustries.com.

- `js/meta-events-industries.js` — Meta Pixel events (browser) + server copy via `/api/meta-event`
- `js/hub-leads.js` — every form posts to the Brenthel Hub (`HUB_LEAD_URL`); falls back to email to info@brenthel.com
- `cloudflare/meta-event-worker.js` — the `/api/meta-event` Worker (paste into Cloudflare; token is a Worker secret, never here)
- Meta: Pixel "Brenthel Industries" 1429487529267438
