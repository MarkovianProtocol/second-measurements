# Gate review, SM-046 (PDB one-year hold), draft of 29 Dec 2026 22:48

Verdict: no FATAL. The central claim stands, but the draft must fix 11 items before publication. count.py was rerun on a scratch copy: rows.csv and summary.json came out byte-identical. Nothing in sm046/ or pdb_recount/ was changed.

## FATAL
None. No current wwPDB, RCSB, PDBe, PDBj or EMDB page that I could read says a hold can be extended. The nearest things are the 2008 committee report (already cited), a user's post of 2014 (M8) and wwPDB's code.

## MUST-FIX
**M1. "Few go past 18 months: 107 of the 1,975" is wrong as written.** 107 is the number past 18 months PLUS 30 days (578 days). 488 are past 548 days. 817 of the 1,975 are unreleased and have not reached 18 months yet, so this list cannot answer the question. Use the 2025 list. Replace with:
> Few go far past 18 months. On the January 2025 list, where nearly all outcomes are known, 95 of the 1,742 late entries passed 18 months by more than 30 days.

**M2. Denominator in the title and first bullet.** 11,902 entries were HPUB/HOLD on 1 January 2026. The 10,452 are those less than a year old then AND deposited by 26 November 2025. The title reads as if 10,452 were all of them. Title:
> The Protein Data Bank's policy says no structure can be held back for more than a year. Of 10,452 on hold in January 2026 that we could follow, 1,975 were, and its own list sets 18-month dates

First bullet:
> Of the 11,902 entries on hold on 1 January 2026, 10,452 were less than a year old then and are old enough to judge now. 1,975 of them (18.9%) passed one year by more than 30 days.

In "What we counted", after "looked up what happened to it", add:
> Entries deposited after 26 November 2025 are left out, because their year plus 30 days has not ended.

**M3. Give the share of all deposits.** "So the share of all deposits is lower" withholds the number a critic will ask for first; the recount has it. Replace that sentence with:
> Structures deposited and released between two lists are not in them, so the share of all deposits is lower. In the second count it was 10.2% of everything deposited in 2024 (1,965 of 19,322), and 8.4% for 2019 to 2025.

(9,636 of 115,167 for 2019-2025. 19,322 equals RCSB's own published 2024 deposit count.)

**M4. "Was still on hold" is not true of 52 entries.** Of the 847 unreleased ones among the 1,975, 636 are HPUB and 159 HOLD now, but 50 are AUTH and 2 WAIT, i.e. back in processing. Replace "if it was released, or was still on hold, more than 30 days after its first anniversary" with:
> if it was released, or was still unreleased, more than 30 days after its first anniversary

and add:
> Of the 1,975, 52 are now awaiting approval or processing and no longer marked as on hold. Without them the share is 18.4%.

**M5. The one-year rule must be shown to apply to the early lists.** The draft judges 2005 by a 2026 policy. It did apply: the RCSB newsletter of July 2003 put the one-year limit on HPUB for new and existing deposits. Add before the table:
> The limit is older than the first list: in July 2003 the archive applied it to structures held for publication, new and already deposited [7].

Reference 7: RCSB PDB Newsletter 18, July 2003, cdn.rcsb.org/rcsb-pdb/general_information/news_publications/newsletters/past_newsletters/news18_jul03.pdf

**M6. The policy's exception clause is cut, and the draft then says the reader has "no way to know".** This is wwPDB's best reply, so quote it whole and meet it. Replace the third quotation bullet with:
> In its introduction: "Given the complex nature of some of the issues that can arise during processing, exceptions to policy are considered on a case-by-case basis by the wwPDB Directors/Heads." It does not mention longer holds.

Replace "But a scientist who reads only the policy ... may take 18." with:
> But the policy's general line on exceptions does not say that a hold can be extended, or for how long. A scientist who reads only the policy could release or withdraw at twelve months without knowing that a longer hold was possible. A reader waiting for a structure would not learn from it that the wait can be 18 months.

**M7. "Late releases come in two groups" leaves out 15 months.** Among late releases for deposits from 2019 (6,940), 2,582 came 165-210 days after the anniversary and 1,095 came 80-120 days after. The code has a three-month letter beside the six-month one. "The first weeks after the year" is also mostly inside the 30 days the draft allows. Replace the first sentence with:
> Most structures not released within the year come out in the few weeks after it. Of those we count as late, the largest group comes out about six months after the year ends, and most of the rest are spread over the months between.

In the letter sentence, replace "has a letter to depositors, added on 20 October 2026, that extends a hold by six months" with:
> has two letters to depositors, added on 20 October 2026, that extend a hold by three or six months. The six-month one says

**M8. Earlier work is incomplete.** (a) The committee's 2006 report discussed "structures that have been ON HOLD more than one year" and accepted that problem-free ones be released at one year, "implemented forthwith". (b) On 1 February 2014 a post on CCP4BB, the crystallographers' public list, said "generally, the PDB will usually allow a further 6 months hold for review or modifications to an already submitted paper" (mail-archive.com/ccp4bb%40jiscmail.ac.uk/msg34065.html). The writer does not present themself as wwPDB staff. So extensions were known to some depositors. Replace the section's text with:
> We found no earlier count of entries held past a year. That it happens was known. In 1998 a letter in Science said the policy of the time was "not uniformly enforced", without figures [6]. In 2006 the archive's advisory committee discussed structures "ON HOLD more than one year" and agreed that those free of problems should be released at one year [8]. In 2014 a post on a crystallographers' mailing list said the archive "will usually allow a further 6 months hold" for a paper under review [9].

References: 8, wwPDB Advisory Committee, 2006 report, cdn.rcsb.org/wwpdb/docs/about/advisory/wwpdbac2006-report.pdf. 9, CCP4BB, "resubmission of pdb", 1 February 2014, the URL above. Do not name the poster.

**M9. "The archive's own public list gives planned hold dates."** Only 2,541 of the 13,819 on hold have one. Replace the bullet with:
> The archive's own public list gives a planned hold date for some entries: 2,541 of the 13,819 on hold on 26 December 2026. For 1,084 of them it is about 18 months after deposit.

**M10. Summary paragraph.** "We followed every structure on hold at each New Year" is not so (entries already over a year old are left out), and "Since 2005 ... Since 2005 ... and nearly one in five" is hard to read. Replace from "We followed" to the end:
> We took the structures that were on hold and less than a year old at each New Year since 2005 (March in 2009) and followed what happened to them. Overall 13% stayed private more than a month past the limit. For those on hold at the start of 2026 it was nearly one in five. Many now come out at about 18 months, a limit the policy doesn't mention.

**M11. "The kindest count".** It also drops every withdrawn entry and any seen in another status past the limit; the draft does not say so. Replace the first sentence with:
> The strictest test of lateness, from the second count: only entries that a list shows on hold past the limit, or with a hold date past it, leaving out all that were withdrawn or went back into processing.

## NOTE
- N1. Stronger evidence than the letter: the public status tool has had "Extend HOLD by 3 months" and "by 6 months" buttons since a change of 12 September 2024 (wwPDB/onedep-webfe_status_update_tasks_v2, commit 9206f121), counting from deposit date plus 12 months. Worth one sentence; the letter alone is two months old and cannot explain earlier years. A letter in code is not proof it was sent.
- N2. The same six-month letter goes on: "If, after this date, you still require your entry to remain unreleased, you will need to withdraw the deposition and submit a new deposition." Re-deposit restarts the clock under a new ID. Our count cannot see it, and it makes the late count too low rather than too high. Worth adding to "What this can't see".
- N3. "For those who ask" is inference. The letters open "Thank you for your message", which supports it; "looks like" is enough hedge.
- N4. 708 against 2 compares lists of different size. As shares: 7.2% of 9,801 and 0.1% of 2,260. Add them if there is room.
- N5. "Followed the same 99,494 entries": every one of our IDs is in the second count's file, but RECOUNT.md prints 99,481 as its pooled total. The 13 are our "not found" entries, withdrawn in the recount. A reader comparing files will ask.
- N6. Of the 142 disagreements, 27 are leap-year days, 104 are from the mid-year lists, 11 are other. Say "Most of the rest".
- N7. The 15-entry page check is not written up in RECOUNT.md, though the 15 pages are saved. My own check: 11 of the 12 released ones match the RCSB API (the twelfth, 5B69, was not returned), 2 are still held and 1 is withdrawn in the current list as stated. A fresh random 20 also matched 20 of 20.
- N8. "HOLD means hold until a date": add "up to one year".
- N9. The fall from 18.6% to 4.2% follows the 2003 rule and the 2006 decision. The dates fit, the cause is not shown. Do not claim it.
- N10. "List dated 26 Dec 2026" is the file's last-modified date. Correct.

- N11. The draft says measured and read on 30 December. The files were fetched late on 29 December local time, which is 30 December in UTC. Fine if the site uses UTC dates.

## FAILED ATTACK
- F1. HPUB/HOLD is really processing trouble. No: unapproved and problem entries have their own codes (AUTH, WAIT, PROC, REPL, REFI, POLC) and are left out. 758 of the 955 over the limit now have a future hold date, so those are planned.
- F2. Publication found, release pending. That takes weeks, and the 30 days cover it. It cannot make a cluster at six months.
- F3. Wrong clock. deposit_date equals the coordinate deposit date for all 955 over the limit now. On the coordinate date, only 2 of the 1,975 stop being late. List and API dates agree for all but 3 of 92,496.
- F4. Format change 2021 to 2022: no blank dates, no duplicate IDs, no jump in the series.
- F5. Leap years: 85 entries sit at exactly 396 days; 27 disagreements in 99,494.
- F6. March 2009 list: labelled, and its 5.7% sits between its neighbours.
- F7. The 30 days do too much. They favour the archive: 23.4% with 14 days. About 70% of releases on or after the anniversary fall inside them.
- F8. Withdrawn-later entries are unfair. Each was seen on a list past the limit while HPUB/HOLD, and none is in the 1,975.
- F9. Batches drive it. Grouped, the share is 20.2%.
- F10. Replaced or re-deposited entries carry old dates. A re-deposit gets a new ID and date; replaced entries carry REPL.
- F11. Prior count exists. None found: Europe PMC (8 queries), web and exa searches in new words, wwPDB staff papers of 2006, 2018, 2019 and 2024. The staff papers all state one year; the 2018 one says unanswered entries are released at the end of it.

Would a structural biologist object? Unfair: no, if M3 and M6 are in. Obvious: partly. Many depositors know or suspect you can ask for six more months. New to them: how many, the growth, and that the policy still says "cannot".

## wwPDB's best reply
"The policy says exceptions are handled case by case, and our advisory committee, in a public 2008 report, endorsed extending holds without changing the guidelines. Depositors with papers in review get three or six months, with a hard stop. About nine in ten structures deposited since 2019 were not late, and the alternative is withdrawal, which gives the public less." The draft answers the 2008 part and grants that 18 months may be reasonable. It does not yet answer the first point (M6) or give the all-deposits share (M3). What remains: the committee endorsed 15 months, not 18, and the text in force says "cannot".

## PASS (35)
1-22. All 22 table rows (followed, past limit, share, 18-month releases) match a fresh run.
23. 13,209 of 99,494, 13.3%; above 14% since 2022; low of 4.2% in 2008; 22 lists.
24. Today: 955 of 13,819, 758 future dates, 175 with none, 1,084 at about 18 months; the current file is unchanged online.
25. 14-day figure 2,510 of 10,706, 23.4%.
26. Groups 693 of 3,428, 20.2%.
27. 3,187 of 53,129, 6.0%, matches the recount output.
28. 99,352 agreements, recomputed.
29. Policy version, title and the HPUB, "cannot be held" and ten-month quotations, live page.
30. Journals page quotation, live page.
31. No mention of hold extensions on the policy, procedure, FAQ or journals pages, live pages (also not on the tutorial or in wwPDB news 2003-2026).
32. Six-month letter: wording, and commit 0ed567cc of 20 October 2026.
33. 2008 report: wording and meeting date of 29 September 2008.
34. 1998 Science letter: "even the current policy is not uniformly enforced", 16 January 1998, first author Wlodawer (Crossref lists the editor instead).
35. No private individual named; only a cited paper's author.

## UNVERIFIED
- U1. RCSB's virtual office hour on PDB policies (25 September 2025) and its Q&A of 3 November 2026. No transcript found. Staff may have mentioned extensions aloud.
- U2. Pages and messages inside a logged-in OneDep session, including the ten-month notice, which may offer an extension.
- U3. CCP4BB was only sampled through mail-archive search; the JiscMail archive was not searched in full. PDBj's and PDBe's help pages loaded almost empty without a browser. Advisory committee slides were searched as extracted text, not as images.

If U1 or U2 turns out to state it, the claim becomes "the policy page does not say so", which is still what the draft claims. Suggested wording for "We found no mention of extensions on its policy, procedure, FAQ or journals pages", add: "We could not see what depositors are told inside the deposition system."
