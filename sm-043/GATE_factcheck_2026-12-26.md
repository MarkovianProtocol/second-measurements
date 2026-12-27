# SM-043 fact-check gate, 26 Dec 2026 (18:30Z)

Draft: `body.html` (11:24 local). Checked against `out/summary.json` (finish 18:24Z), `out/rows.csv`, `data/raw/`, README, RECONCILE, the skeptic gate, the SM-041 clone and live page, and live GitHub, Ubuntu, Docs and Bomfather sources. body.html was not edited. Scratch script: `/private/tmp/claude-501/s/863230873398/scratchpad/fc43/recomp.py`. It has its own dpkg comparator and reads Readmes with `git show` at each deploy commit.

## VERDICT: PASS WITH FIXES

Every headline and table number matches summary.json. I recomputed 24 rows from the raw USN JSON and the Readme at each deploy commit, using my own version comparator: 16 random rows (two seeds) and 8 chosen ones (jq 8202-1, SQLite 8565-1, telnet 8387-1 ×2, telnet 7992-1, glibc 9730-1 slim, D-Bus 9728-1 u26, Bind 8648-1 slim).
- 23 rows match exactly: fixed version, fixing image version and days to 0.01.
- The 24th is ubuntu22-arm64 USN-8737-1. It differs only because my script does not stop at GA end. The CSV gives 8.36 d, which is correct by design.
- Every commit time equals the recorded deploy time.

All quotes are verbatim. The live repo has not changed (see below). There are nine fixes: one factual error (curl/wget on 26.04), one self-contradiction (earlier freezes), one fairness overstatement (the 14-day ceiling), one wrong source for a claim (#13271), and five precision fixes.

## MUST-FIX

**F1. The curl and wget CVEs on 26.04 are wrong.** CVE-2026-8926 was fixed on resolute in June by USN-8487-1 (8.18.0-1ubuntu2.2; the 26.04 images carry 2ubuntu2.8). It is still open only on the three 24.04 images. For wget, CVE-2024-10524 (6.5, low) is `not-affected` on resolute.
- Current: "For curl, 3 of the 12 CVEs apply to 24.04 and all 12 to 26.04. The 9.1 is CVE-2026-8926, which Ubuntu rates low."
- Corrected: "For curl, 3 of the 12 CVEs apply to 24.04 and 11 to 26.04. The twelfth, CVE-2026-8926, was fixed on 26.04 in June (USN-8487-1). It is the 9.1, which Ubuntu rates low, so the 9.1 applies only to the three 24.04 images. On 26.04 the highest is 7.5. For wget, the 6.5 does not apply to 26.04, where the highest is 6.1."

**F2. "Earlier freezes do not show misses" contradicts the next sentences.** The inetutils notice in the same paragraph is a miss. The paragraph also cites #14104, which is an Azure PowerShell issue: the freeze is only mentioned in its 29 May comment. SM-041 found no freeze notice for Christmas 2025.
- Current: "Earlier freezes do not show misses. The June 2026 freeze (#14104) ended …"
- Corrected: "Earlier freezes show one miss. The June 2026 freeze, mentioned in a 29 May comment on #14104, ended …"
- Current: "Over Christmas 2025, GnuPG USN-7946-1 came on 8 January …"
- Corrected: "In the Christmas 2025 gap, for which we found no freeze notice, GnuPG USN-7946-1 came on 8 January …"

**F3. The 14-day ceiling understates GitHub's own definition on the deploy-finish clock.** A notice published just after build N is cut waits for build N+1. That deploy can finish up to 11 days after deploy N, which itself finished a median 4.6 days (max 9.45) after its build. So the ceiling under GitHub's definition is about 11 + 4.6 ≈ 16 days on the headline clock. A GitHub engineer would raise this. The floor (rollout-start clock, 44) is not affected much.
- Current: "That is about 11 days, plus the README's 2–3 days of rollout. A notice can wait about 14 days and still fall within it."
- Corrected: "That is about 11 days, plus the README's 2–3 days of rollout, about 14 days. A notice that just missed a build can wait longer. Here builds finished deploying a median 4.6 days after they were cut, so on this clock the limit is nearer 16 days. 42 pairs ran past 17 days, 27 of them on the rollout-start clock, all inside SM-041 gaps over 14 days."
- Consider leading the short version with the floor count (44) or with >17 d (42).

**F4. #13271 does not confirm the removal.** It is a user report titled "unattended upgrades are not properly disabled", closed with no maintainer confirmation. The source is the build script: `images/ubuntu/scripts/build/configure-apt.sh` lines 70–71, `apt-get purge unattended-upgrades`, at ea8eb228. ubuntu-slim's configure-apt.sh has no such line, and its Readme does not list the package.
- Current: "#13271 confirms the image build removes unattended-upgrades [4]."
- Corrected: "The build script for the full Ubuntu images purges unattended-upgrades (configure-apt.sh, lines 70–71). ubuntu-slim's build does not install it."

**F5. The ubuntu-slim cutoff date is wrong.** count.py skips notices published before slim's first tracked deploy on 4 Aug, not 29 Jul. That leaves out USN-8625-1, which would have been 55.2 d.
- Current: "ubuntu-slim before 29 July 2026 … are not counted."
- Corrected: "ubuntu-slim notices published before its first tracked deploy on 4 August 2026 are not counted. That leaves out OpenSSL USN-8625-1 of 30 July, which would have run 55.2 days."

**F6. Ubuntu rates CVEs, not notices.** USN-9730-1 has 1 high CVE and 5 medium. USN-9728-1 has 1 high and 4 medium.
- Current (short version): "without two fixes that Ubuntu rates high"
- Corrected: "without two fixes that each include a CVE Ubuntu rates high"
- Current (Right now): "and Ubuntu rates both high."
- Corrected: "and each includes one CVE that Ubuntu rates high."

**F7. GitHub expects a date; it did not state one.** The source says "we expect new rollouts starting on January 4".
- Current: "GitHub says rollouts start on 4 January."
- Corrected: "GitHub expects rollouts to start on 4 January."

**F8. The review was scripted, not by hand.** The skeptic gate used `verify.py`.
- Current: "re-derived 23 rows by hand"
- Corrected: "re-derived 23 rows one at a time with its own script"

**F9. "Run it yourself" leaves out what the scripts need.** count.py reads `sm041/out/summary.json` and `rows.csv`. extract_apt.py needs the SM-041 runner-images clone and `match.csv`.
- Add: "count.py also reads SM-041's out/ files. extract_apt.py needs SM-041's clone of actions/runner-images."
- With `-I`, a user-site install of python-debian is ignored, so it must be installed in the interpreter's own site-packages, such as a venv.

## Notes (should-fix)
- README line 71 is the **Beta** section; line 76 is GA. Cite line 76 alone, or say "71 (Beta) and 76 (GA)".
- The #15589 author, v-sergei-pyshnoi, shows as CONTRIBUTOR. The page says "maintainer", but SM-041 says "A member of the runner-images team". Use the same wording.
- #216000 had two replies on 19 Dec, from Claniel and vishalhabib99. Neither is in the GitHub org. "GitHub has not replied" is true. Suggest: "Two other users answered; no one from GitHub has."
- "If it means Ubuntu high or critical, the two … are the only ones": CVE-2026-41256 (jq) could not be retrieved, so add "of the CVEs we could retrieve".
- Docs also say "The update process takes several days". Quoting it would be fair to GitHub.
- June freeze: 26.04 deployed on 11 Jun from 4 Jun builds. It was in preview then, so the "12 June / 7 June" wording holds for the GA images.
- Bomfather is described correctly. It counted 214 apt packages but scanned only 348 Python, Ruby and npm packages, finding 16 vulnerable.
- Update "17:40 UTC / 18.0 days" at publish time.

## Live state, checked 26 Dec 18:26Z
- No Ubuntu Readme commit and no Ubuntu release since 18 Dec.
- ubuntu24's Readme was last changed by ab6736e9 on 4 Dec (20261129.29.1).
- The commits after clone HEAD ea8eb228 (9b351ebc … 21e90020) are source changes, such as #15569 removing .NET 9 from ubuntu-24. None is a deploy.
- Nothing has deployed since the draft was written.

## Verified
- Every number in the short version, the results table, the floor table, severity and status. State totals: 16+6+6+5+5 = 38 open. The 9 open pairs over 14 d are all on ubuntu24.
- The 293/17/43 split of first-build-after-notice.
- Reverts dropped: median 9.73, 73 over 14 d, 6 over 28 d.
- The recount steps.
- Readme package counts, 69–93.
- Status CVSS and priorities from `data/raw/ubuntu_cve` for all 17 notices, with per-release status.
- Ship dates: slim 17 Dec 15:23 (8.90 d); others 18 Dec 11:32 (9.73 d). All deploys of 17–18 Dec were built on 13–14 Dec.
- 26.26 d to 4 Jan.
- Docs, README and #15589 quotes are verbatim.
- #14633: Version 20260728.2.1, filed 25 Aug.
- Questions to GitHub: answerable and not leading. Keep.
