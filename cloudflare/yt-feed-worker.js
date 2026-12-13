/* Cloudflare Worker: GET /api/yt-feed for brenthelindustries.com (and test.)
   Replaces the old Netlify function. Reads the channel's public YouTube feed and returns
   [{ id, t, d }] (video id, title, YYYY-MM-DD), newest first. The page adds any videos it
   doesn't already list. Cached for 1 hour. No keys needed.
   Routes: test.brenthelindustries.com/api/yt-feed, brenthel.com/api/yt-feed (added 12/13, live once proxied at GO)
   Source of truth: this file in the brenthel-industries-site repo. */
const CHANNEL = 'UChPMYiaGY8vMWGs0gFpyc5w';   // Brenthel Industries (@brenthelindustries27)

const unescape = s => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname !== '/api/yt-feed') return new Response('Not found', { status: 404 });
    if (request.method !== 'GET') return new Response(null, { status: 405, headers: { Allow: 'GET' } });
    const cache = caches.default;
    const key = new Request('https://cache.brenthel/yt-feed');
    const hit = await cache.match(key);
    if (hit) return hit;
    let list = [];
    try {
      const r = await fetch('https://www.youtube.com/feeds/videos.xml?channel_id=' + CHANNEL, { cf: { cacheTtl: 3600 } });
      if (r.ok) {
        const xml = await r.text();
        for (const e of xml.split('<entry>').slice(1)) {
          const id = (e.match(/<yt:videoId>([\w-]{11})<\/yt:videoId>/) || [])[1];
          const t = (e.match(/<title>([\s\S]*?)<\/title>/) || [])[1];
          const d = (e.match(/<published>(\d{4}-\d{2}-\d{2})/) || [])[1] || '';
          if (id && t) list.push({ id, t: unescape(t.trim()).slice(0, 200), d });
        }
      }
    } catch (e) { list = []; }
    const res = new Response(JSON.stringify(list), {
      headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=3600' }
    });
    if (list.length) ctx.waitUntil(cache.put(key, res.clone()));
    return res;
  }
};
