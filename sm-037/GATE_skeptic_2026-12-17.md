# SM-037 adversarial gate: the view of a lawyer for 13D filers, 17 Dec 2026

**Not dead.** About a quarter of first 13Ds still miss any deadline that plausibly applies. But 31.8% "late under the five-business-day rule" overstates by roughly 4 to 7 points. Two band labels on the page are wrong, and both are MUST FIX.

Kill condition checked first: the paper dies if most of the "late" filings were never under a five-business-day deadline. That is not what I found. In a 46-filing stratified sample, 25 are clearly late under 13d-1(a), and in most of the rest the filing is late under any other rule as well. The 13d-1(d) problem is real and concentrated in the 6–30 day bands.

---

## 1. Does the five-day clock run from the cover's date of event?

### Sample
- **Design:** 46 late filings drawn with `random.Random(20261217)`, stratified by band: 12 from 6–10 bd, 12 from 11–30, 12 from 31–250, 10 from >250. Script: `(reviewer scratch files, not kept)`.
- **What I read:** each cover plus Items 3–6.
- **Classes:** (a) clearly late under 13d-1(a)/(e)–(g); (b) arguably never under a five-business-day deadline; (c) date of event wrong or unclear.

| Band | n | (a) | (b) | (c) |
|---|---|---|---|---|
| 6–10 | 12 | 6 | 5 | 1 |
| 11–30 | 12 | 8 | 3 | 1 |
| 31–250 | 12 | 6 | 2 | 4 |
| >250 | 10 | 5 | 5 | 0 |
| **Total** | 46 | **25** | **15** | **6** |

**(a) Clearly late, 25 filings.** Mostly de-SPAC or reverse-merger consideration (CDI 101.05 confirms a 13D is required), private purchases, and note conversions.

0000950170-25-090208, 0001641172-25-000982, 0001104659-26-115597, 0001213900-25-084722, 0000947871-25-001032, 0000950170-25-017802, 0001213900-26-015615, 0001493152-25-009535, 0001213900-26-025899, 0001493152-25-019712, 0001493152-26-018541, 0001493152-25-016258, 0001104659-25-099266, 0001213900-26-038543, 0001213900-26-095166, 0002126287-26-000001, 0001193125-26-018264, 0001104659-26-045241, 0001213900-25-048513, 0001493152-26-055367, 0001096906-26-001629, 0002106590-26-000003, 0001493152-26-043552, 0001683168-26-005875, 0001493152-26-043321.

In three of these the cover date understates lateness: Zoomcar -015615, Raytech -025899, and Graphjet (listed under (c)).

**(b) Arguably not under a five-day deadline, 15 filings.**

Holders who owned before the class was registered fall under CDI 101.01/103.01: they file a 13G under 13d-1(d) within 45 days after quarter end, and owe no 13D.
- SPAC sponsors whose founder shares predate the IPO, with placement units under 2%:
  - 0001213900-25-090826 Talon
  - 0001213900-26-058455 Vernal
  - 0001213900-25-039121 Crane Harbor
  - 0001213900-26-016730 K2
- Pre-IPO venture or insider holders:
  - 0000947871-26-000814 OrbiMed / Braveheart
  - 0001213900-25-071815 Delixy
  - 0001493152-25-025860 BTCS Labs: bought 100% of a shell before it registered
- **On time under 13d-1(d):** all seven above.
- **Late under either rule:** 0001493152-26-035147 and 0001493152-26-035145 (JBDI, pre-IPO holders), and 0001213900-25-023797 (Nutriband founder stock from 2016).

Other routes out of the five-day rule:
- **13d-1(b) qualified institution, no control purpose stated:** 0002052595-26-000044 (TD, BlackRock MuniVest II VMTP). On time under the 13G (b) deadline.
- **Not a 13(d) class:** 0002069861-26-000005, 100% of an unregistered "Series NMC Preferred" class of an OTC company. No filing was owed at all.
- **Crossed 5% because shares outstanding fell, with no acquisition (CDI 103.08):** 0001193125-26-057702 (David Hayne, URBN). Even under the 13G deadline (17 Feb 2026) it was one day late.
- **Crossed 5% through option or RSU vesting, so the 13(d)(6)(B) "no more than 2% in 12 months" argument applies:**
  - 0000950170-25-051626, Donaghy / Universal Insurance
  - 0001380106-25-000185, Spignesi / Rapid Micro

  Both are late under either rule.

**(c) Date wrong or unclear, 6 filings.**
- 0000929638-26-002599, AMG BBH fund: seed purchase on 20 May, but the cover gives 1 July.
- 0001213900-25-043302, Graphjet: the agreements are dated 22 Apr **2024** but the cover says 2025. It is about 250 bd later than shown.
- 0000897101-26-000112, Mistras: 12/31 placeholder; shares came by gift.
- 0001104659-26-090388, XWELL: crossing by option vesting; date unclear.
- 0002157971-26-000001, LogicMark: 12/31 placeholder; crossing likely from a reverse split.
- 0001493152-26-018974, SMX: crossing from reverse splits plus RSUs; the filer is at 3.08% on the filing date.

### Census check (all 650 late filings)
- **Method:** I pulled EDGAR submissions for all 1,458 issuers.
- **Late at a registration date:** 113 late filings have a date of event within ±10 days of the issuer's first 8-A12B/12G or 10-12B/12G, which marks an IPO or listing date.
  - 82 of the 113 were filed inside the 13d-1(d) window (45 days after quarter end).
  - Of those 82:
    - 32 are SPAC sponsors at the SPAC IPO
    - 17 are other pre-IPO holders
    - 17 are de-SPAC holders of a newly registered holdco (weaker argument: CDI 101.05 points to a 13D)
    - 16 are other cases
  - Output: `(reviewer scratch files, not kept)`, `split.json`.
- **Investment-company issuers:** 73 filings, 32 late (44%). These are seed and sponsor positions in tender-offer and interval funds and private BDCs, including Hamilton Lane, StepStone, Franklin, BlueArc/AMG Pantheon, Lincoln, NYLIM.
  - 13(d)(1) covers registered closed-end funds by statute, so these are not exempt as a class.
  - A seed bought before the fund's N-8A or Form 10 falls under 103.01, and continuous-offering funds produce passive crossings (103.08).
  - Two dates go back to 2023: StepStone Infrastructure 0001193125-26-260317 and Oxford Park 0001213900-26-112195.
- **No Section 12 evidence:** 15 late filings are on issuers with no 8-A or Form 10 and no exchange listing, possibly 15(d)-only filers. Six more had a Form 15-12 filed before the event. About 20 filings at most.
- **Unregistered preferred classes:** 4 late filings (Greater Cannabis, Nutra Pharma, RYVYL Series C, Mineralrite).
- **Qualified institutions (IA/BK/IC/BD/IV/EP):** 39 late filings, 23 of them inside the 13G (b) window.

### How much (b)+(c) moves 31.8%
- **Sample-weighted estimate:** about 140 of the 650 late filings (±~50) are (b) cases that met the alternative deadline. Most sit in the 6–10 band (5 of 12) and the 11–30 band (3 of 12). That leaves about 500–510 late under any applicable rule, **24–25%**.
- **Census floor:** removing only the 82 registration-date cases gives 568, **27.7%**.
- **Extreme bound a hostile reader could quote:** if every late filing were judged against a 45-days-after-quarter deadline, 456 of the 650 would be on time and the rate would fall to 194/2,047 = **9.5%**. The sample does not support this, because 25 of 46 are plain 13d-1(a) cases.
- **(c) cuts both ways.** In 3 of the 46, the true date makes the filing later still. MCB, the SEC's own case, put its filing date on the cover as the date of event.

## 2. Prior art
Two extended searches and two standard ones found no published rate of late initial 13Ds after the 2024 amendments: nothing from SEC/DERA, from law-firm surveys, on SSRN or from vendors. The closest work:
- **Bebchuk, Brav, Jackson & Jiang (2013), "Pre-disclosure accumulations by activist investors"** (Harvard/Columbia; SEC comment 4-624). About **10%** of activist hedge-fund 13Ds were filed after the 10-day window (1994–2007 sample). The page's own old-rule sensitivity gives 28.8%. **The page should cite this and explain the gap:** the population differs, since activists are counseled filers and the page's set is dominated by de-SPAC, IPO and OTC holders.
- **Samir Doshi, "The Timing of Schedule 13D"** (Harvard Forum, June 2019). Argues for calendar-day counting and says about 50% of filings hinged on that question. Not a rate.
- **Law-firm summaries of the Sept 2024 and May 2026 enforcement.** The May 2026 announcement was three settlements; MCB is one of them. Commentary describes "roughly two weeks late" and a $109k Kanen penalty. No rates.

Nothing close. The novelty claim holds.

## 3. Fairness and conflict with the SEC

**MUST FIX: wrong labels on the bands.** `bd` is business days *after the event*, not days *late* (late = bd − 5). Three places are affected:
- The headline "286 of them by more than 30 business days" and the bullet "286 were more than 30 business days late" are wrong. bd>30 means more than 25 days late. The number of filings more than 30 days late (bd>35) is **264**.
- "48 were more than 250 business days late": bd>255 gives **45**.

Either relabel these as "filed more than 30 business days after the event" or change the numbers. A filer's lawyer will find this first.

**MUST FIX: the page asserts the five-day deadline for every filing without saying 13d-1(d) exists.** The page itself notes "many had just listed or merged", and that is exactly where CDI 101.01/103.01/103.08/103.09 put holders on a 13G timetable instead. At minimum:
- add a sensitivity line that drops filings whose date of event falls at the issuer's Section 12 registration (82–113 filings);
- state the range, about 25–28%;
- add a sentence saying holders who owned before registration, or crossed 5% passively, may owe only a 13G.

**SHOULD FIX: MCB counting.**
- The order says "17 business days after"; the page's method counts 18 (verified: May 7 → June 3 with Memorial Day excluded gives 18). The order counts the days elapsed before the filing day, while the page counts the filing day as well. Late/on-time is unaffected, since both put the deadline at 14 May.
- Say once that "by our count day 18; the SEC calls it 17 business days after". "370 filings at least that late" uses bd ≥ 18 and is internally consistent. On the SEC's count, bd ≥ 17 gives 383.
- Also use MCB on the page: its cover gave the filing date (June 3) as the date of event. That is the SEC's own proof that cover dates can *hide* lateness, which supports reading the measurement as a floor.

**SHOULD FIX: headline gloss.** "with any aim to influence it" is wrong as a test. A 13D is owed by anyone over 5% who is not eligible for a 13G, including passive officers, directors and holders over 20%. Many filers in the set say "investment purposes only". Suggest "...and doesn't qualify for the short form".

**SHOULD FIX: investment-company issuers.** Show them as their own line (32/73 late) or as an exclusion sensitivity. Fund sponsors seeding their own funds is a different story, and they are the easiest cases to call misclassified.

**SHOULD FIX: individuals in rows.csv.** The page invites readers to the 286 names. Some of the individuals are (b) cases:
- David Hayne crossed 5% with no acquisition;
- pre-IPO founders (JBDI, Delixy, Nutriband);
- executives crossing 5% through award vesting.

Labelling them "late" in a public CSV is the unfair-embarrassment risk. Options:
- add a column flagging events within ±10 days of first Section 12 registration, and passive or no-acquisition cases;
- or say in the CSV header that "late" means "filed more than 5 business days after the stated date" and is not a legal finding.

**OK.** Every statement I checked matches its source:
- the counting method follows the CDI and 13d-1(i)(2);
- EDGAR closure days are handled;
- the 10 pm rule is right;
- the $75,000 MCB penalty and the 14 May / 3 June dates match the order;
- the 2024-148 press-release quote and "Alphabet, Goldman Sachs" match the release's headline.

The "Link Co" exclusion is fine, though "implausible" reads less like a gotcha than "can't be true".

## 4. What a reader could use against the headline
1. **The 30/250 mislabel** (above): checkable in one minute from rows.csv.
2. **13d-1(d) holders.** 82 late filings with an event at the issuer's IPO or registration were filed inside the 13G window. The SPAC-sponsor cluster alone is 32, and every SPAC lawyer knows the founder-share analysis.
3. **The 6–10 band.** 173 filings; in my sample 5 of 12 were arguably not subject to the five-day rule at all. "Late by one to five days" has a weaker base than the page implies.
4. **The 24-filing hand check.** It verified that dates are plausible, not that the five-day rule applied. Expand it to cover deadline applicability with the (a)/(b)/(c) split above, and publish the list.
5. **Issuers with no Section 12 evidence or unregistered classes.** About 20–25 filings. Small, but each one is an "it wasn't even a 13(d) class" gotcha.

None of these takes the rate below about 24% on the evidence in hand. The finding survives as "about one in four first 13Ds is filed after any deadline that plausibly applies; 31.8% are filed more than five business days after the date the filer gives".
