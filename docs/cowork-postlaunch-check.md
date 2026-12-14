# Cowork: post-launch check for brenthel.com (live since 12/13/2026)

Paste everything below the line into Claude Cowork (Chrome). Jonathan is signed in to Hetzner, Google, Meta, Cloudflare, Enom and GitHub.

---

Post-launch check for my website brenthel.com (went live 12/13; brenthelindustries.com now redirects to it).
Rules for every part:
- READ ONLY unless a step says "change". For steps marked "ASK ME", stop and ask before clicking the final button.
- Never print or copy any password, key or token value. If a page asks for a password, stop and ask me to type it.
- If a login is missing, skip that part and say so. Screenshot anything that looks wrong and keep going.

PART A - The live site (5 min)
1. Open https://brenthel.com, https://www.brenthel.com, https://brenthelindustries.com and https://brenthelindustries.com/pages/about-us. Write the final address each one lands on and whether the padlock shows.
2. On https://brenthel.com: does the hero video play? Open the menu, then Vehicles, a vehicle page, Pre-Owned, Shop, Contact. Note anything broken or slow (more than 5 seconds).
3. Open https://brenthel.com/livery-builder.html, change any color, and at "Send request" use Name "TEST Cowork - please ignore", Email info@brenthel.com, Notes "TEST - please ignore". Send. Write the exact message shown. If an email app opens instead, say so and close it without sending.

PART B - Hetzner server (read only), at console.hetzner.cloud
4. Find server "brenthel-industries" (5.78.213.157). Write the project and account name. Read: Backups (on/off, count, newest date), Graphs (7 days CPU, disk, network: anything near 100%?), and the project's Security > SSH Keys (any listed?).
5. Click the server's Console icon (">_"). At "login:" type root, then ask me to type the password.
6. Type exactly: bash /srv/brenthel-industries/tools/server-audit.sh  and press Enter. It changes nothing. It shows 5 parts and pauses after each. Copy each part's text exactly, then press Enter. After "AUDIT DONE", type exit and press Enter.

PART C - Google
7. Google Search Console (search.google.com/search-console): list the properties you see for brenthel.com and brenthelindustries.com and whether each is verified.
   - If a brenthel.com property exists: under Sitemaps, if https://brenthel.com/sitemap.xml is not submitted, submit it (change, OK). Write the status shown.
   - ASK ME: if both properties are verified, open the brenthelindustries.com property > Settings > Change of address, pick brenthel.com, and stop before the final "Confirm" button. Tell me what it shows.
   - If brenthel.com has no property, don't create one; tell me.
8. Google Ads (ads.google.com, account 784-003-0811): Goals > Conversions. Find the website lead conversion. Write its status (for example "Recording conversions", "No recent conversions", "Unverified") and the last 7 days count.

PART D - Meta (business.facebook.com, portfolio 1005085086191284)
9. Events Manager > dataset "Brenthel Industries" (Pixel 1429487529267438) > Overview: for the last 24 hours, list each event (PageView, ViewContent, Lead, Contact) with Browser and Server counts, and the "Event match quality" or deduplication notes if shown. Note which website domains appear.
10. Business settings > Brand safety > Domains: is brenthel.com listed and verified? Is brenthelindustries.com? Don't add anything; just report.
11. Business settings > Users > System users > "Conversions API System User": open its tokens or assigned assets and write whether a token expiry date is shown (date or "Never"). Don't generate or copy any token.

PART E - Domains (read only)
12. Enom (enom.com): for brenthelindustries.com, and for brenthel.com if it's there, write the expiry date and whether auto-renew is ON.
13. Cloudflare (dash.cloudflare.com, account "Jonathan@brenthel.com's Account"): for brenthel.com write: SSL/TLS mode, Edge Certificates expiry, and whether any Origin Certificate is listed (with its expiry). Also check whether "Health Checks" or "Notifications" has any site-down alert set up (yes/no). Same for brenthelindustries.com: SSL mode and whether the Redirect Rule "brenthelindustries.com to brenthel.com" is on.

PART F - GitHub cleanup (change; I've approved it)
14. Open https://github.com/JBrenthel/brenthel-industries-site/branches and delete only these temporary branches if they're there: claude/audit-oldurls, claude/hub-check, claude/lighthouse-compare, claude/site-check-fixes, claude/speed. Never delete "main".

REPORT back to me as plain text, one section per part (A-F), short lines. For Part B include the full text of all 5 audit parts exactly as shown (names and dates only, no secret values).
