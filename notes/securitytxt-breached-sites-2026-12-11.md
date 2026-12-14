# How many breached sites publish a security contact? Scott Helme's 2023 count, rerun, 11 Dec 2026

Of the 979 domains in Have I Been Pwned's breach list, 60 serve a usable security.txt today (6.1%). For 18 of them, the Wayback Machine has a capture showing no file after HIBP had loaded their breach; 16 had one archived before. Scott Helme counted 11 of 641 in July 2023 (1.7%), but that count came from a run that recorded redirects as failures; on today's data his rule gives 17 of the same 641, and following redirects gives 40.

Why it matters: Troy Hunt's post of 23 November on breach disclosure (written by Claude at his request, as he says in it) says the first problem is finding a human, and its first fix for companies is: "Publish a security contact, for example in a security.txt file, and make sure someone reads it." Hunt asked how many breached sites have the file in a tweet of 23 July 2023; Helme's post of 26 July 2023 answered it and said it would be interesting to see how this tracks.

Our path: on 11 December 2026 we requested https://<domain>/.well-known/security.txt for every domain in HIBP's public breach list (api/v3/breaches) and in Helme's published list, recording each redirect, the final status, the Content-Type, and whether the body has a "Contact:" field (RFC 9116 requires one).

| | Helme's 641 domains (his 2023 list) | All 979 HIBP breach domains |
|---|---|---|
| First response 200, text/plain (Helme's relaxed rule) | 17 (2.7%) | 29 (3.0%) |
| Same, with charset=utf-8 | 11 (1.7%) | 16 (1.6%) |
| Redirects followed, text/plain, Contact field | 40 (6.2%) | 60 (6.1%) |
| Redirects followed, charset=utf-8, Contact field | 25 (3.9%) | 34 (3.5%) |

- Redirects: the most common first answer is a redirect (441 of 979: 301, 302, 307 or 308), usually to the www host; RFC 9116 allows them. Six of today's 60 redirect to another company's or host's file: elance.com to upwork.com, hautelook.com to nordstromrack.com, whmcs.com to webpros.com, autocentrum.pl to holding.wp.pl, songtrivia2.io to songtrivia.io, and mckesson.com to a file on Microsoft Azure storage.
- Helme's 2023 baseline depends on which of his two published lists you read. His relaxed list, behind the 11, records facebook.com, adobe.com and dropbox.com as 301 redirects. His strict list records a 200 text/plain answer for those same sites and for 83 domains in all (6 passing, 77 failing only on the charset), so that run evidently reached files behind redirects. On that run the 2023 count would be about 83, not 11. Neither list records whether the file had a Contact field, so we don't compare 2023 to 2026 beyond this.
- 146 of the 979 domains gave no HTTPS answer at all (DNS, TLS, timeouts, dropped connections). Of the 833 that answered, the 60 are 7.2%.
- Nine of Helme's 11 relaxed passes from 2023 still pass with redirects followed; 8fit.com and mangadex.org no longer do.

When the file appeared, from the Wayback Machine's captures of each site's security.txt (the domain, its www host, and any redirect target), against the date HIBP added the breach:

| The 60 that serve security.txt today | |
|---|---|
| An archived copy exists from before HIBP loaded the breach | 16 |
| A capture after the breach was loaded shows no file; the file came later | 18 |
| Can't tell: the first archived copy is after the breach, with no earlier capture showing no file | 25 |
| Not in the archive (Wayback refuses songtrivia2.io) | 1 |

The 18 include yahoo.com (breach loaded December 2013; no file in December 2021; file by December 2022), twitter.com (loaded August 2022; no file in February 2023; file by 31 May 2023), snapchat.com (loaded January 2014; file by December 2025) and soundcloud.com (loaded January 2026; file by April 2026). How strong each is: 16 rest on a 404 capture, 2 (yahoo.com, twitter.com) on an HTML page where the file should be; 6 have no archived file at all, only today's live one; and for 4 (elance.com, hautelook.com, whmcs.com, autocentrum.pl) the file is the parent or successor company's, reached by redirect. The archive files the bare and www hosts under one key, so a no-file capture on one host can't rule out a file on the other. Wayback dates are bounds, not exact dates.

What this does and doesn't show: a security.txt file is a published contact, not proof anyone reads it, which is the second half of Hunt's advice. HIBP's list is the breaches Hunt has loaded, not all breaches. A site that blocks automated requests (403) counts here as not serving the file.

**14 December 2026: the Expires field.** RFC 9116 requires two fields: Contact, and Expires, the date after which the file should be treated as stale. The table above checks Contact only. On 14 December we re-read all 60 files and checked Expires. 31 have a valid one. 24 have no Expires line, among them canva.com, patreon.com, snapchat.com, tumblr.com, vimeo.com and archive.org. 3 have expired: twitter.com on 1 January 2024, deezer.com on 30 July 2023 and locally.com on 14 January 2026. 2 give a date in a form RFC 9116 doesn't allow: mckesson.com (2028-04-21, no time) and odido.nl (2027-10-06T13:17, no seconds or time zone). So 29 of the 60 don't fully meet RFC 9116. yahoo.com's file expires on 31 December 2026.

Files: scan.py (the requests), wayback.py and wayback2.py (Wayback Machine lookups), analyze.py (every number above), expires.py (the 14 December Expires check), output.txt, results.json, timing.json, data/ (HIBP's breach list as read, Helme's 2023 lists from github.com/ScottHelme/hibp-breached-sites-security-analysis, our scan and Wayback responses, the 60 files as read on 14 December and the Expires verdicts), SHA256SUMS.
