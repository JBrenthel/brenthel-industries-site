/* ============================================================
   BRENTHEL INDUSTRIES — Meta events (browser side)
   Serve at /js/meta-events-industries.js and load it just before </body>
   (after the site's inline script, because it wraps the site's go() page switcher).

   The site is one page that swaps sections with go('vehicles'), go('build') ...
   so this fires a PageView on every section change, plus:
     ViewContent  vehicle detail, compare, pre-owned listing, build configurator, services, parts, shop product
     Contact      clicks on phone / email / text links
     Lead         sent by hub-leads.js after a form is saved in the Hub
   Every event goes to the Pixel AND POST /api/meta-event (same event_id → counted once).
   Add ?metadebug=1 to the URL to log events in the console.
   ============================================================ */
(function () {
  'use strict';
  var ENDPOINT = '/api/meta-event';
  var DEBUG = /[?&]metadebug=1/.test(location.search);
  var VIEW_PAGES = { vdetail: 'Vehicle', compare: 'Compare', listing: 'Pre-owned listing', preowned: 'Pre-owned',
                     build: 'Build configurator', service: 'Service', services: 'Services', parts: 'Parts catalog',
                     product: 'Shop product', vehicles: 'Vehicles', livery: 'Livery builder' };

  function uid() { return (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2); }
  function cookie(n) { var m = document.cookie.match('(?:^|; )' + n + '=([^;]*)'); return m ? decodeURIComponent(m[1]) : null; }
  var KEEP = ['fbclid', 'gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
  var qs = new URLSearchParams(location.search);
  try {
    KEEP.forEach(function (k) { if (qs.get(k)) sessionStorage.setItem('bm_' + k, qs.get(k)); });
    if (qs.get('fbclid') && !sessionStorage.getItem('bm_fbc_ts')) sessionStorage.setItem('bm_fbc_ts', String(Date.now()));
    if (!sessionStorage.getItem('bm_landing')) sessionStorage.setItem('bm_landing', location.href);
  } catch (e) {}
  function kept(k) { try { return sessionStorage.getItem('bm_' + k); } catch (e) { return null; } }
  function fbc() { var c = cookie('_fbc'); if (c) return c; var id = kept('fbclid'); return id ? 'fb.1.' + (kept('fbc_ts') || Date.now()) + '.' + id : null; }
  function tracking() {
    if (window.BR_OPTOUT) {   // opted out: no ad ids; the Hub skips its Meta server event when ads_opt_out is set
      var o = { landing_page: kept('landing') || location.href, page_url: location.href, ads_opt_out: '1' };
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) { var v = kept(k); if (v) o[k] = v; });
      return o;
    }
    var t = { fbp: cookie('_fbp'), fbc: fbc(), landing_page: kept('landing') || location.href, page_url: location.href };
    KEEP.forEach(function (k) { var v = kept(k); if (v) t[k] = v; });
    return t;
  }

  function track(name, data, opts) {
    data = data || {}; opts = opts || {};
    var id = opts.eventId || uid();
    if (window.BR_OPTOUT) { if (DEBUG) console.log('[meta] skipped (opted out)', name); return id; }   // Your Privacy Choices / GPC
    if (window.fbq) fbq('track', name, data, { eventID: id });
    if (!opts.browserOnly) {
      var body = JSON.stringify({ event_name: name, event_id: id, event_source_url: location.href, custom_data: data, fbp: cookie('_fbp'), fbc: fbc() });
      try {
        if (navigator.sendBeacon) navigator.sendBeacon(ENDPOINT, new Blob([body], { type: 'application/json' }));
        else fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: body, keepalive: true });
      } catch (e) {}
    }
    if (DEBUG) console.log('[meta]', name, id, data);
    return id;
  }

  function heading() {
    var p = document.querySelector('.page.active');
    var h = p && p.querySelector('h1, h2');
    return h ? h.textContent.replace(/\s+/g, ' ').trim().slice(0, 100) : '';
  }
  var lastView = null;
  // page = section name; view = full hash (e.g. "listing/abc"), so a second truck counts as its own view.
  function onPage(page, view) {
    view = view || page;
    if (view === lastView) return;
    lastView = view;
    track('PageView');
    if (VIEW_PAGES[page]) {
      setTimeout(function () {   // let the section render its title first
        track('ViewContent', { content_category: VIEW_PAGES[page], content_name: heading() || VIEW_PAGES[page] });
      }, 150);
    }
  }

  // Wrap the site's page switcher.
  // The route is the path (/contact, /vehicle/<id>) or, for pages without their own file, the hash (#parts/bodies).
  function current() {
    var h = (location.hash || '').slice(1).split('?')[0];
    if (!h) h = location.pathname.replace(/^\/+|\/+$/g, '').replace(/(^|\/)index\.html$/, '');
    h = h || 'home';
    var page = h.split('/')[0];
    if (page === 'vehicle') page = 'vdetail';
    return { page: page, view: h };
  }
  function report() { setTimeout(function () { var c = current(); onPage(c.page, c.view); }, 0); }  // after the site updates the hash
  if (typeof window.go === 'function') {
    var origGo = window.go;
    window.go = function () { var r = origGo.apply(this, arguments); report(); return r; };
  }
  ['openListing', 'openProduct', 'openParts', 'openShop'].forEach(function (fn) {   // detail views set #listing/<id> etc.
    if (typeof window[fn] === 'function') { var o = window[fn]; window[fn] = function () { var r = o.apply(this, arguments); report(); return r; }; }
  });
  report();

  // Phone / email / text clicks.
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[href^="tel:"],a[href^="mailto:"],a[href^="sms:"]');
    if (a) track('Contact', { content_name: a.getAttribute('href').split(':')[0] });
  }, true);

  window.brenthelMeta = { track: track, tracking: tracking };
})();

/* ---- Google Ads lead conversion (enhanced conversions) ----
   Call after the Hub saves a lead:  brenthelGoogleLead({ email, phone, value, eventId })
   Uses the same eventId as the Meta Lead so the Hub, Meta and Google all match. */
(function () {
  var SEND_TO = 'AW-744962714/XETmCNSBjsYdEJr1nOMC';
  window.brenthelGoogleLead = function (d) {
    d = d || {};
    if (typeof window.gtag !== 'function') return;
    var ud = {};
    if (d.email) ud.email = String(d.email).trim().toLowerCase();
    if (d.phone) { var p = String(d.phone).replace(/\D/g, ''); if (p.length === 10) p = '1' + p; if (p) ud.phone_number = '+' + p; }
    if (!window.BR_OPTOUT) {   // opted out: no Google Ads conversion or user data; GA4 still counts the lead
      if (ud.email || ud.phone_number) gtag('set', 'user_data', ud);
      var ev = { send_to: SEND_TO, currency: 'USD', value: d.value || 1 };
      if (d.eventId) ev.transaction_id = d.eventId;
      gtag('event', 'conversion', ev);
    }
    if (window.GA4_ID) gtag('event', 'generate_lead', { send_to: window.GA4_ID, currency: 'USD', value: d.value || 1, transaction_id: d.eventId });
  };
})();
