# SM-040 adversarial gate — 2026-12-24

Reviewer task: try to break "46 of 272 Linux base updates (16.9%) not fully rebuilt within 12 h". Verified against live primary sources (MCR catalog API, ubuntu.azurecr.io `_manifests`, docker-library/repo-info + official-images via GitHub API, local dotnet/versions git clone, dotnet/dotnet-docker issues). `scripts/analyze.py` reproduces the published numbers exactly. Experiments were run on a scratch copy; nothing in `out/` was changed.

Promise text verified verbatim in the live dotnet/dotnet-docker README, "Image Update Policy" (line 104).

## Verdict

No fatal issue. One event is mis-clocked and should come out (46 → 45). Two disclosure fixes are needed. Under the most Microsoft-favourable defensible combination, **21 of 221 (9.5%)** were late, in 14 episodes, worst 253.9 h. That is a real miss rate under every reading.

## MUST-FIX

**1. Azure Linux 3.0, 20 Nov 2026 (55.9 h) is a false late event.** The MCR dated tag `3.0.20261120` has `createdDate` 2026-11-20 12:42 but `lastModifiedDate` 2026-11-22 17:43, checked live. Microsoft overwrote the dated tag. The original digest (`sha256:a3546fb21809…`, now gone from the catalog, which is why it shows in `unmatched`) was rebuilt by .NET at 20 Nov 16:48 (20 images, 4.1 h). The replacement digest `a333b323…` was really published at 22 Nov 17:43 and rebuilt at 22 Nov 20:34 (2.9 h). Both are on time. This is the only dated tag in the period whose lastModified differs from createdDate, and it happens to be a late event. Fix: clock MCR events at `lastModifiedDate` when it differs, or drop the event. New headline: **45/271 (16.6%), >24 h 26, >48 h 15, 21 episodes.**

**2. Azure Linux 4.0: 6 of the 46 need a caveat or a sensitivity row.** All six fall in 11–17 Nov 2026. .NET's first GA (11.0.0) images on `azurelinux/core:4` were built on 10 Nov. Before that they were RC builds, so the window opens one day after the images entered scope. The package change is unknown for all six (no rpm database). The dated tags (`4-YYYYMMDDNN`) arrive almost daily, and two of the six digests (11 and 12 Nov) were never built on and were superseded after 24 h. Four of the six were closed by a single build at 17 Nov 04:34. Floating-tag history can't be checked. The README's Limits section only discusses azurelinux-beta, so readers are never told that AL4 GA is in the count.

**3. The text contradicts itself, and the kill-check wording overstates.**
- `summary.json meta.unit` says the headline covers "all repos: … monitor, aspire-dashboard, yarp". The README and the code say core only (runtime-deps, runtime, aspnet, sdk). Fix meta.
- "38 changed packages" includes 11 events whose only change is the `*-release` marker. The defensible number is 27, and it should lead.
- The package diff was run only on late MCR/ACR events, so on-time events were never tested. Excluding marker-only or no-change events therefore shrinks the numerator but not the denominator. Say this wherever that exclusion is offered.

## NOTE

**4. Worst 8, re-checked by hand. All hold to within a minute**, except the AL4 caveat above:
- Ubuntu 26.04, 27 Jun: ACR createdTime 11:19:49 (live). In image-info, snapshot 7c91e5d (1 Jul) still shows resolute on `215ce47…` (10 Jun). Snapshot 40886c6 shows `b5d8146…` built 8 Jul 20:29. Lag 273 h.
- Debian bookworm-slim, 14 Jul: official-images merge 13 Jul 23:56, repo-info 14 Jul 03:57, rebuilt 24 Jul 17:53. The 23 Jul snapshot still shows all 24 images unrebuilt. 254 h, or about 258 h from the merge.
- Ubuntu 22.04, 29 Jun (225 h) and Ubuntu 24.04, 10 Nov (188 h): ACR times confirmed live, and both are stale in later snapshots (59 h and 167 h). Docker Hub ubuntu tags moved 2 Jul and 12 Nov, which is consistent.
- CBL-Mariner 2.0, 12 Mar (91.5 h): the floating `2.0` lastModified is 21:00:45, 10 s after the dated tag. That verifies the floating-tag clock for this event.
- AL4 11/12/13 Nov (132, 108, 84 h): catalog times confirmed live. Caveat in item 2.

**5. Only 9 of the 46 can be proven from snapshots alone.** For those 9, a committed image-info snapshot taken more than 12 h after T still shows every in-scope image on the pre-T base. The other 37 rely on no build being overwritten between commits. Evidence for that: commits follow each publish run, with a median of 2.1 h from build to commit, and the gaps around these events (e.g. 20–31 Jan, 10–17 Nov) contain no commits at all. Overwriting can only make a lag look longer. The README should state the 9/37 split.

**6. The lates are bulk misses, not one odd image.** In 45 of 46 events, every in-scope image was late. The exception is bookworm 7 Apr 2026 (16 of 24 late: arm32/arm64 at 31 h, amd64 at 7 h), which is also a no-package-change re-push. The first-image sensitivity (45) holds.

**7. Clocks.**
- Ubuntu: ACR createdTime = tag move is plausible. Every long-lived 22.04/24.04 index in the period was built on by .NET, and all channel tags (`noble`, `_edge`, `_stable`) currently move within 1 minute of each other. Only current tags can be checked.
- MCR: the dated tag and the floating tag move together, verified on the current and Mar-2026 CBL tags.

**8. Wording.**
- "Promise" is fair. Reporter #7258 quoted the policy as a commitment, and the maintainer apologised and fixed it. Still, the heading reads "Image Update Policy", so quote it as a policy.
- The policy's own example is `windows/nanoserver:ltsc2025`, yet #5062 says Windows has no automatic rebuild. Leaving Windows out is generous to Microsoft. Say so, because this is itself a gap between claim and practice.

## Microsoft-favourable headline (sequential)

| step | late / n | % | >24 h | >48 h | episodes | max h |
|---|---|---|---|---|---|---|
| as published | 46/272 | 16.9 | 27 | 16 | 22 | 273.2 |
| fix 20 Nov misclock | 45/271 | 16.6 | 26 | 15 | 21 | 273.2 |
| + drop no-package-change re-pushes | 43/255 | 16.9 | 25 | 15 | 20 | 273.2 |
| + drop `*-release`-marker-only | 32/244 | 13.1 | 20 | 13 | 19 | 273.2 |
| + drop Azure Linux 4.0 | 26/228 | 11.4 | 16 | 9 | 17 | 273.2 |
| + drop announced windows (#6527, #7233, #7258) | **21/221** | **9.5** | 11 | 6 | 14 | 253.9 |

The last row is biased in Microsoft's favour because of the one-sided package check. Not applied, because they can't be defended: a 24 h supersede rule (it would also drop 22.04 9 Nov, giving 20/220), a .NET 8/9 end-of-support week for jammy, a Patch-Tuesday freeze (never announced), and "12 h from detection" (unknowable).

Remaining 21 include: Debian 14 Jul 2026 (254 h), Ubuntu 22.04 29 Jun (225 h), Ubuntu 24.04 10 Nov (188 h), CBL-Mariner 12 Mar (91.5 h), Alpine 3.22/3.23 28 Jan 2026 (67.6 h, an OpenSSL fix).
