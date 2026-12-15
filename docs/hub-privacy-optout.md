# Hub change: honor the website's ad-tracking opt-out (12/15)

For the Brenthel Hub thread (repo JBrenthel/brenthel-hub). Jonathan approved the website side on 12/15.

When a visitor has opted out of ad tracking on brenthel.com (browser Global Privacy Control signal, or the
"Opt out" button at brenthel.com/privacy#choices), the website now sends `tracking.ads_opt_out: "1"` with the lead
and leaves out fbp, fbc, fbclid and gclid. The website itself sends no Meta or Google Ads events for that visitor.

The Hub still sends its own Meta Conversions API "Lead" (hashed email, phone, name, IP, user agent) for every lead.
For opted-out visitors it must not. Change, and nothing else:

1. `functions/leads.js`, the tracking whitelist in the lead parser: add `ads_opt_out` to the copied keys.
2. Where `metaPayload(...)` is sent to Meta (the Lead server event): skip it when `lead.tracking.ads_opt_out === '1'`.
   Save the lead, emails and CRM card exactly as now.
3. Optional: show "Ad tracking: opted out" on the lead card so the team knows not to upload this person to ad audiences.

Test on brenthel-hub-test: post a lead with `tracking: {ads_opt_out: '1'}` → saved, emails sent, no Meta CAPI call
(check logs). A normal lead still sends the Lead event. Then deploy and add a line to web/changes.json.
