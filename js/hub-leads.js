/* ============================================================
   BRENTHEL INDUSTRIES — send every website form to the Brenthel Hub
   Serve at /js/hub-leads.js, load just before </body> AFTER meta-events-industries.js.

   Today the forms either open the visitor's email app (contact, shop order) or go nowhere
   (Build Yours request, newsletter). This replaces those four handlers so each one:
     1) POSTs to the Hub lead intake (Hub saves it, emails the team, sends Meta "Lead")
     2) shows the thank-you note
     3) fires the browser copy of Lead with the Hub's event ID
   If the Hub can't be reached, it falls back to the old email-app behavior so nothing is lost.
   ============================================================ */
(function () {
  'use strict';
  // >>> Set this to the Hub's lead intake URL (Hub Claude chat builds it — see hub/lead-intake.md)
  var HUB_LEAD_URL = 'https://hub.brenthel.com/api/lead';   // live Hub (switched 12/13)
  var SITE = 'brenthel.com';   // the Hub refuses any other value ("Unknown site")
  var FALLBACK_EMAIL = 'info@brenthel.com';   // brenthelindustries.com has no mailbox

  function ids() { return (window.brenthelMeta && window.brenthelMeta.tracking()) || { page_url: location.href }; }
  function clean(s) { return String(s || '').replace(/[<>&"']/g, ''); }
  function val(f, n) { var el = f.elements[n]; return el ? String(el.value || '').trim() : ''; }

  function postLead(payload) {
    payload.site = SITE;
    payload.tracking = ids();
    payload.website = '';  // honeypot passthrough (Hub rejects if a bot fills a hidden "website" field)
    return fetch(HUB_LEAD_URL, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
    }).then(function (r) { if (!r.ok) throw new Error('Hub ' + r.status); return r.json(); })
      .then(function (res) {
        if (res && res.eventId && window.brenthelMeta) {
          var d = { content_name: payload.type, content_category: payload.interests ? payload.interests.join(', ') : payload.type };
          if (payload.value) { d.value = payload.value; d.currency = 'USD'; }
          // Advanced matching for the browser Lead: the Pixel hashes em/ph itself before sending (better match quality).
          if (window.fbq) {
            var am = {};
            if (payload.email) am.em = String(payload.email).trim().toLowerCase();
            var ph = String(payload.phone || '').replace(/\D/g, ''); if (ph.length === 10) ph = '1' + ph; if (ph) am.ph = ph;
            if (am.em || am.ph) { try { fbq('init', '1429487529267438', am); } catch (e) {} }
          }
          window.brenthelMeta.track('Lead', d, { eventId: res.eventId, browserOnly: true });
        }
        if (res && res.eventId && payload.type !== 'Newsletter signup' && window.brenthelGoogleLead) {
          window.brenthelGoogleLead({ email: payload.email, phone: payload.phone, value: payload.value, eventId: res.eventId });
        }
        return res;
      });
  }
  function mailFallback(subject, lines) {
    location.href = 'mailto:' + FALLBACK_EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));
  }
  function busy(f, on) { var b = f.querySelector('[type=submit]'); if (b) { b.disabled = on; b.style.opacity = on ? .6 : ''; } }

  // 1) Contact page form
  window.submitForm = function (e) {
    e.preventDefault(); var f = e.target;
    var picks = [].slice.call(f.querySelectorAll('input[name=interest]:checked')).map(function (i) { return i.value; });
    var err = document.getElementById('chipErr');
    if (err) err.style.display = picks.length ? 'none' : 'block';
    if (!picks.length) { var c = document.getElementById('interestChips'); if (c) c.scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
    var lead = { type: 'Website inquiry', interests: picks, name: val(f, 'name'), email: val(f, 'email'), phone: val(f, 'phone'), message: val(f, 'message') };
    var note = document.getElementById('formNote');
    busy(f, true);
    postLead(lead).then(function () {
      f.reset();
      if (note) { note.innerHTML = 'Thanks, ' + clean(lead.name.split(' ')[0]) + '! We got your message and will reach out shortly.'; note.style.display = 'block'; }
    }).catch(function () {
      mailFallback('Website inquiry: ' + picks.join(', '), ['Interested in: ' + picks.join(', '), 'Name: ' + lead.name, 'Email: ' + lead.email, 'Phone: ' + lead.phone, '', lead.message]);
      if (note) { note.innerHTML = 'Your email app should open with your message ready to send. If it didn\'t, email us at <a href="mailto:' + FALLBACK_EMAIL + '">' + FALLBACK_EMAIL + '</a>.'; note.style.display = 'block'; }
    }).then(function () { busy(f, false); });
  };

  // 2) Build Yours configurator — includes the full spec + price
  window.submitBuild = function (e) {
    e.preventDefault(); var f = e.target;
    // This form's inputs have no names: name = first visible text box, email = the email box, phone = the next text box.
    var boxes = [].slice.call(f.querySelectorAll('input')).filter(function (i) { return i.type !== 'hidden' && i.type !== 'email' && i.type !== 'submit'; });
    var emailBox = f.querySelector('input[type=email]');
    var total = parseInt(String((document.getElementById('buildTotalField') || {}).value || '').replace(/[^0-9]/g, ''), 10);
    var spec37 = typeof buildState === 'object' && buildState && buildState.id === 'spec-truck-37';
    var lead = { type: 'Build request', interests: spec37 ? ['Truck Build', 'Spec 37'] : ['Truck Build'], program: spec37 ? 'Spec 37' : undefined,
      name: boxes[0] ? boxes[0].value.trim() : '', email: emailBox ? emailBox.value.trim() : '', phone: boxes[1] ? boxes[1].value.trim() : '',
      build_recap: (document.getElementById('buildRecapField') || {}).value || '', value: isNaN(total) ? undefined : total };
    var note = document.getElementById('buildNote');
    busy(f, true);
    postLead(lead).then(function () {
      if (note) { note.innerHTML = '✓ Build request sent — our team has your exact spec &amp; price and will reach out shortly.'; note.style.display = 'block'; }
    }).catch(function () {
      mailFallback('Build request', ['Name: ' + lead.name, 'Email: ' + lead.email, 'Phone: ' + lead.phone, '', lead.build_recap]);
      if (note) { note.innerHTML = 'Your email app should open with your build ready to send.'; note.style.display = 'block'; }
    }).then(function () { busy(f, false); });
  };

  // 3) Shop order request (cart)
  if (typeof window.sendOrder === 'function') {
    var origOrder = window.sendOrder;
    window.sendOrder = function (e) {
      e.preventDefault(); var f = e.target;
      var lines = [], sub = 0;
      try {
        lines = cart.map(function (c) { var p = PRODUCTS.find(function (x) { return x.id === c.id; }); sub += p.price * c.qty;
          return c.qty + ' x ' + p.name + ' (' + p.sub + (c.size ? ', size ' + c.size : '') + ')'; });
      } catch (err) {}
      var lead = { type: 'Shop order request', interests: ['Parts'], name: val(f, 'name'), email: val(f, 'email'), phone: val(f, 'phone'),
        order_lines: lines, value: sub || undefined };
      busy(f, true);
      postLead(lead).then(function () {
        f.style.display = 'none';
        var n = document.getElementById('orderNote');
        if (n) { n.innerHTML = 'Thanks! We got your order request and will reach out to confirm and take payment.'; n.style.display = 'block'; }
      }).catch(function () { origOrder.call(f, e); }).then(function () { busy(f, false); });
    };
  }

  // Shared sender for standalone landing pages (e.g. /sandcar): same Hub post, Meta Lead and Google conversion.
  window.brenthelPostLead = postLead;

  // 4) Newsletter signup (footer)
  window.joinList = function (e) {
    e.preventDefault(); var f = e.target;
    var em = val(f, 'email') || ((f.querySelector('input[type=email]') || {}).value || '').trim();
    var n = document.getElementById('joinNote');
    postLead({ type: 'Newsletter signup', email: em }).then(function () {
      if (n) n.style.display = 'block'; f.reset();
    }).catch(function () {   // don't lose the signup: hand it to the visitor's email app instead
      mailFallback('Newsletter signup', ['Please add me to the Brenthel list: ' + em]);
      if (n) { n.innerHTML = 'Your email app should open to finish signing up.'; n.style.display = 'block'; }
    });
  };
})();
