# SM-043 prior-art check: security-fix lag in GitHub-hosted runner images

Checked 26 Dec 2026. Searched the web (general, arXiv, vendor blogs), the actions/runner-images issues and discussions (via `gh search` with: CVE, USN, security update, security patches, unattended-upgrades, outdated, vulnerability scan, openssl vulnerable), community.github.com, docs.github.com, the runner-images README and SECURITY.md.

VERDICT: PARTIAL. Nobody has published per-gap counts of security fixes missing from runner images, or any measurement of how long an image carries a package after its fix was released. What exists: one snapshot scan of a single image, several single-CVE issue reports, and a few academic papers on nearby topics.

## Relevant items

1. **Bomfather, "GitHub's ubuntu-latest Runners Have 1,681 Packages and 9 HIGH-Severity Vulnerabilities"** (9 Oct 2025)
   https://bomfather.dev/blog/gh-runners-are-filled-with-vulns/ (mirror: https://bomfather-docs.pages.dev/blog/gh-runners-are-filled-with-vulns)
   - What it measured: one inventory of an ubuntu-latest runner, image version not named ("may have tested an older image"). It checked 348 Python, Ruby and npm packages against OSV and found 16 vulnerable packages with 63 vulns (9 high). It did not scan APT or Conda packages.
   - How it differs: one image at one moment, and no Ubuntu/APT packages at all. It doesn't measure time since a fix was released, gaps between deployments, or anything across releases.
   - Closest prior work. Cite it as the snapshot that SM-043 extends over time.

2. **actions/runner-images single-CVE issue reports.** These are anecdotes, each about one CVE, with no aggregate count:
   - #13987 "Ubuntu runners are CVE-2026-31431 vulnerable" (Copy Fail kernel bug, 30 Apr 2026). Closed 15 May. A maintainer wrote that `algif_aead` was already disabled in the images, and added: "any necessary updates will come with our regular workflow". https://github.com/actions/runner-images/issues/13987
   - #13877 CVE-2026-23268/23269 on the Ubuntu 24.04 image 20260111.209.1 (1 Apr 2026). Fixed by the kernel in ubuntu24/20260406.80; "We will update our images as soon as Ubuntu with patched kernel be available in Azure Marketplace" (a maintainer on #13987). https://github.com/actions/runner-images/issues/13877
   - #14554 "All images are installing versions of Docker that is vulnerable to the CopyEscape exploit", CVE-2026-17106 (13 Aug 2026). Still OPEN. Windows images were fixed by 14 Sep and Ubuntu was "working on" it. https://github.com/actions/runner-images/issues/14554
   - #15018 eMudhra intermediates still trusted, CVE-2026-111943 (21 Oct 2026, OPEN). https://github.com/actions/runner-images/issues/15018
   - #15027 PHP2Shell CVE-2026-109618/109619 (22 Oct 2026). https://github.com/actions/runner-images/issues/15027
   - #9349 Docker runc/BuildKit/Moby CVEs not fixed in Ubuntu images. Filed 14 Feb 2024, "deployed now" 29 Feb, about 15 days. https://github.com/actions/runner-images/issues/9349
   - #8511 curl 8.4.0 security update (Oct 2023). https://github.com/actions/runner-images/issues/8511
   - Discussion #10016, CVE-2024-1086 on 20.04/22.04 (Jun 2024). https://github.com/actions/runner-images/discussions/10016
   - How they differ: each is one CVE, raised by a user, with no systematic count. They work as ground-truth examples and as cases to check the method against.

3. **actions/runner-images #1757** "Update Ubuntu images packages more frequently and/or run apt upgrade as part of job setup" (Oct 2020 to Mar 2021, closed). Users raised the problem of a stale package base, but nobody measured it. GitHub's statements on that issue are quoted below. https://github.com/actions/runner-images/issues/1757

4. **actions/runner-images #13271** "unattended upgrades are not properly disabled" (Nov 2025). Confirms that the image build removes `unattended-upgrades`, so a runner VM gets no security updates beyond what was baked into its image. That is the mechanism that makes the gap between images matter. https://github.com/actions/runner-images/issues/13271

5. **actions/runner-images #15589** (24 Dec 2026, OPEN), filed by MarkovianProtocol, i.e. our own SM-041 cadence paper: 326 of 1,027 GA image-weeks brought no new image, and 120 gaps ran longer than 14 days. A maintainer replied on 25 Dec. SM-043 would be the follow-through on this paper ("what was missing during those gaps"). https://github.com/actions/runner-images/issues/15589

6. **community discussion #211028** "Node.js security patch rollout for GitHub-hosted runners" (22 Oct 2026). Asks when the 21 Oct Node.js security fixes would reach hosted runners. There's no staff reply, and community members "cannot confirm the exact rollout status". https://github.com/orgs/community/discussions/211028

7. **StepSecurity blog, CVE-2026-109518 (apt package swap to root).** Tells GitHub-hosted users to check the installed apt version against the runner-image release notes. It gives advice and doesn't measure anything. It's also a candidate case for SM-043 (apt in the image vs Ubuntu's fixed version). https://www.stepsecurity.io/blog/cve-2026-109518-apt-package-swap-root (Canonical: https://ubuntu.com/blog/apt-vulnerability-fixes-available)

8. **Academic, nearby but different:**
   - "Quantifying Security Issues in Reusable JavaScript Actions in GitHub Workflows" (MSR 2024): CVEs in the npm dependencies of actions, not in the runner image. https://www.researchgate.net/publication/382933602
   - Hassan Onsori Delicheh, "Mitigating Security Issues in GitHub Actions" (2024): workflows pin outdated action versions. https://orbi.umons.ac.be/bitstream/20.500.12907/48447/1/Hassan2024-EnCyCriSSVM.pdf
   - USI ICSA 2026 paper on how long vulnerabilities in GitHub Actions dependencies persist (action dependencies, not the image). https://design.inf.usi.ch/sites/default/files/biblio/icsa2026.pdf
   - "Unpacking Security Scanners for GitHub Actions Workflows" (arXiv 2601.14455): workflow scanners. https://arxiv.org/pdf/2601.14455
   - Shu et al., outdated Docker Hub images and vulnerabilities (arXiv 1811.12874): the same question for container images, not runner VMs. https://arxiv.org/pdf/1811.12874
   - None of these measures the GitHub-hosted runner VM images.

9. **Not relevant (self-hosted runner / third-party mirrors):** actions/runner #4070 (vulnerable npm in the self-hosted runner bundle), https://github.com/actions/runner/issues/4070; THEKROLL-LTD/mirror-actions-runner per-version CVE scans, https://github.com/THEKROLL-LTD/mirror-actions-runner/issues/5. These cover the runner agent, not the hosted VM image.

## GitHub statements on updates and security for runner images (verbatim)

**No published security-update SLA exists.** The README, the docs and SECURITY.md give no deadline for shipping security fixes. SECURITY.md only points to the HackerOne bug bounty ("If you discover a security issue in this repo, please submit it through the GitHub Security Bug Bounty"). The statements below are the ones the paper can test:

- runner-images README (https://github.com/actions/runner-images):
  - "Images are updated on a weekly cadence." (Beta and GA sections)
  - "We typically deploy weekly updates to the software on the runner images."
  - "Usually, image deployment takes 2-3 days"
  - "The images generally contain the latest versions of packages installed except for Ubuntu LTS"
  - "Third-party repositories are re-evaluated every year to identify if they are still useful and secure."
- docs.github.com, About GitHub-hosted runners (https://docs.github.com/en/actions/concepts/runners/github-hosted-runners):
  - "When you use a GitHub-hosted runner, machine maintenance and upgrades are taken care of for you."
  - "The software tools included in our GitHub-owned images are updated weekly."
  - "The update process takes several days, and the list of preinstalled software on the `main` branch is updated after the whole deployment ends."
- Maintainer maxim-lobanov, #1757, 12 Feb 2021 (https://github.com/actions/runner-images/issues/1757#issuecomment-778059093):
  - "After image generation, image state is frozen (snapshot is generated) and applied to all VMs. After running builds, machine is reverted to the snapshot. We don't modify image state somehow after image-generation ... We regenerate images and redeploy VMs on weekly basis and it means that apt package index can be 1 week old."
- Maintainer al-cheb, #1757, 8 Oct 2020: "Currently, we deploy a new image once a week or two, but sometimes external factors block a deployment and there is nothing we can do from our side."
- Maintainer v-SergeiRadich, #13987, 15 May 2026: "any necessary updates will come with our regular workflow"
- Maintainer reply on #13987, 30 Apr 2026: "We will update our images as soon as Ubuntu with patched kernel be available in Azure Marketplace."

The strongest claim to test is "machine maintenance and upgrades are taken care of for you" (docs), together with "updated weekly". With unattended-upgrades removed (#13271), every security fix depends on the next image, so the security exposure in each gap measured by SM-041 can be counted directly.

## Kill-condition result

Kill condition: someone has already published per-gap counts of security fixes missing from runner images. **Not tripped.** The thread is alive.
