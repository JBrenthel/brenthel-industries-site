# Cowork: pre-launch check (server audit + form test + GitHub cleanup)

Paste everything below the line into Claude Cowork (Chrome). Jonathan is signed in to Hetzner, Google (info@brenthel.com mailbox) and GitHub.

---

Pre-launch check for brenthelindustries.com. Three parts. Rules for all parts:
- Do NOT change, delete, restart, resize or buy anything unless the step says so.
- Never print or copy any password, key or token value. If a page asks for a password, stop and ask me to type it.
- Take a screenshot whenever something looks wrong, and keep going with the other steps.

PART A: Hetzner server (read-only), at console.hetzner.cloud
1. Find the server "brenthel-industries" (IP 5.78.213.157). Write down the project name and which account you're in. If it's not there, check every project, then tell me it's not in this account and skip to step 3.
2. On that server, read: Backups tab (on/off, how many, date of newest), Snapshots, Graphs (CPU, disk, network for 7 days; anything near 100%?), and under the project's Security > SSH Keys, whether any key is listed.
3. Click the server's Console icon (">_" top right). At "login:" type root, press Enter, then ask me to type the password myself.
4. Type exactly: bash /srv/brenthel-industries/tools/server-audit.sh  and press Enter. It changes nothing. It shows 5 parts and pauses after each. Copy each part's text exactly, then press Enter for the next. After "AUDIT DONE", type exit and press Enter.

PART B: Test every website form once on https://test.brenthelindustries.com
These go to the live Hub on purpose. For every form use: Name "TEST Cowork - please ignore", Email info@brenthel.com, Phone (951) 555-0100, and put "TEST - website form check, please ignore" in any message or notes box.
5. Contact page (/contact): tick "Parts", fill in, Send. Note the message shown under the form.
6. Build & Price (/build): pick any truck, click through to the request form at the bottom, fill in, send. Note the message.
7. Parts (/parts): open any part, click its request or quote button, which opens the contact form; fill in and send.
8. Shop (/shop): open any shirt, pick a size, add to cart, open the cart, fill in the order request, send. Note the message.
9. Footer of any page: newsletter box "Email address", enter info@brenthel.com, Subscribe.
10. Livery Builder (/livery-builder.html): change any colour, then at "Send request" fill in, send. Note the message.
For each form write: form name, the exact message shown after sending, and whether your email app opened (if it opened, the Hub was not reached: say so and close the email draft without sending).
11. Gmail (info@brenthel.com mailbox): search "TEST Cowork". List each email (subject, time). Do not reply.
12. https://hub.brenthel.com > Clients > Requests & Reports: count cards from "TEST Cowork" and note each card's source line. Read only; don't edit or delete them.

PART C: GitHub cleanup (this one changes something; I've approved it)
13. Go to https://github.com/JBrenthel/brenthel-industries-site/branches and delete only these 5 temporary branches: claude/audit-oldurls, claude/hub-check, claude/lighthouse-compare, claude/site-check-fixes, claude/speed. Never delete "main".

REPORT back to me as plain text:
- Part A: project/account, backups (on/off, count, newest), SSH keys yes/no, graph notes, then the full text of all 5 audit parts.
- Part B: one line per form (steps 5-10), the emails found (step 11), the Hub cards found (step 12).
- Part C: branches deleted.
