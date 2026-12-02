# Editorial log 2026-12-02

Guard: no run-authored post dated today; the 2026-12-02T09:00Z post how-to-build-an-incident-response-playbook-for-a-credential-leak is pre-scheduled (committed 2026-11-15), so the run proceeded. GSC quick fixes already done (11-02 log). Hub exists; both articles link it. Timely cap: 2 timely CVE posts already this week (Drupal 11-30, GeoServer 12-01), so Article B is a cluster piece, not a KEV advisory (TYPO3 CVE-2026-125160 and Rejetto HFS CVE-2026-61500, added 11-30, were screened and deferred).

## Topic selection
- Dropped candidate 1 (KEV before CVE record): already answered by kev-time-to-listing (takeaway + FAQ "Can a CVE be in KEV before the CVE record is published?").
- Deferred candidate 2 (SPDX vs CycloneDX vuln blocks) and 3 (versionType audit; overlaps cve-affected-versions-lessthan-defaultstatus-versiontype).
- Picked A: OSV schema ranges (new spec, not in INDEX), B: GHSA vs CVE join to KEV/EPSS (cluster; Dependabot workflow). Different categories (appsec / security-operations).

## Fact-check: Article A (osv-schema-ranges-introduced-fixed-last-affected-ghsa)
Claim | Primary source | Date | Status | Scope
- Spec version "Version 1.9.3 (November 30, 2026)"; event semantics; "Only **a single type** ... is allowed in each event object"; "may be "last_affected" or "fixed" events, but not both"; "**strongly recommended** to use `fixed`"; last_affected "hard ceiling ... at the time of publication"; ECOSYSTEM "arbitrary, uninterpreted strings"; IsVulnerable pseudocode; limit "*" implicit | raw ossf/osv-schema main docs/schema.md | fetched 2026-12-02 | VERIFIED (verbatim) | spec
- database_specific "subject to change without notice. Consuming systems should not rely on them"; last_known_affected_version_range "not representable in OSV format" | advisory-database README @11d8f435 | VERIFIED (verbatim)
- Advisories published in OSV format | docs.github.com GitHub Advisory Database page (WebSearch+WebFetch) | VERIFIED
- 12,918 files under github-reviewed/2026; 678 withdrawn (659 "Duplicate Advisory"); 12,240 live; all schema_version 1.4.0; 24,464 ranges all ECOSYSTEM; 0 multi-introduced; 0 limit | ghsa_stats.py on commit 11d8f435 (2026-12-02 03:39Z) | VERIFIED (computed)
- Live: 23,877 affected; 23,747 ranged; 130 versions-only; fixed 22,028; last_affected 1,603; introduced-only 116 (79 with "<" string: Go 49, Maven 10, npm 9, Packagist 7, PyPI 3, crates 1); fixed+"<=" 6,526; fixed+"<" 101; withdrawn open ranges 210 | ghsa_stats2.py | VERIFIED (computed)
- Ecosystem split of affected entries (all 12,918 files) | ghsa_stats.py | VERIFIED (computed)
- Examples GHSA-3325-v43h-43rv (CVE-2026-102904), GHSA-62vg-58rm-qff7 (CVE-2026-111752), mercurius GHSA-v66j-6wwf-jc57, netty GHSA-w9fj-cfpg-grvv (CVE-2026-33871), frigate GHSA-vg28-83rp-8xx4 (CVE-2026-33125), GHSA-3r78-rqg8-95gg withdrawn | record JSON | VERIFIED (data)
- Evaluator output lines | osv_affected.py run 2026-12-02 (packaging 26.3) | VERIFIED (run)
- osv.dev expands ranges into versions | spec text | QUALIFIED (spec claim; osv.dev API not tested)

## Fact-check: Article B (ghsa-vs-cve-join-github-advisories-to-kev-and-epss)
- GHSA ID format/regex /GHSA(-[23456789cfghjmpqrvwx]{4}){3}/ | advisory-database README | VERIFIED (verbatim)
- aliases/upstream/related definitions | OSV schema.md | VERIFIED (verbatim)
- "The GitHub Advisory Database includes EPSS scores from FIRST for advisories containing CVEs with corresponding EPSS data." | docs.github.com | VERIFIED (quoted via WebFetch)
- Dependabot alerts only from reviewed advisories | docs.github.com (WebFetch paraphrase) | QUALIFIED ("per GitHub's docs", limits section only)
- 38,182 reviewed files, 1,294 withdrawn, 36,888 live; 33,200 one CVE alias, 3,688 none, 0 multi; 0 CVEs with >1 GHSA; no related/upstream/non-CVE aliases; database_specific keys only severity/cwe_ids/github_reviewed/github_reviewed_at/nvd_published_at (no EPSS/KEV) | ghsa_join.py + grep | VERIFIED (computed)
- No-CVE by year folder | script | VERIFIED (computed)
- KEV 2026.11.30 1,810 entries; 138 GHSA matches; 284 package rows; severity C67/H64/M7; ecosystem per-GHSA split; 7 Moderate table rows incl. dateAdded and EPSS | ghsa_kev_epss.py + kev.json + EPSS 2026-12-01 (v2026.06.15) | VERIFIED (computed)
- 9 KEV GHSAs EPSS<0.1; KEV shortDescription quotes for CVE-2025-54313, CVE-2025-30154, CVE-2026-45321; 42 @tanstack packages | KEV + script | VERIFIED (verbatim/computed)
- EPSS: 33,001 present, 199 missing, median 0.00669, >=0.1 1,518, >=0.5 620; severity split of all live | script | VERIFIED (computed)
- Script output 47,559 rows, 5,133 no-CVE rows | run 2026-12-02 | VERIFIED (run)

## Notes
- github/advisory-database: depth-1 blobless sparse clone of advisories/github-reviewed works (~38k files, < 2 min).
- osv-vulnerabilities.storage.googleapis.com (osv.dev bulk zips) from shell: proxy 403.
- Covers: William Warby rulers (WahfNoqbYnM), Edge2Edge Media chain (t1OalCBUYRc); previewed, no brands. Rejected DYWD8FIqtd4 (tag printed "2022").

## Next-session candidates
1. [spec] OSV GIT ranges and limit events: how osv.dev and distributions (Debian, Alpine, Go vulndb) encode commit ranges vs ECOSYSTEM, and when a scanner needs the repo | guide | engineers matching C/C++ or vendored code | raw ossf/osv-schema docs/schema.md, golang/vulndb data/osv, pypa/advisory-database vulns/*.yaml | must not repeat osv-schema-ranges-introduced-fixed-last-affected-ghsa, linux-kernel-cve-records-affected-versions-stable-branches
2. [cluster] GHSA without a CVE: what the 3,688 no-CVE advisories are (ecosystem, severity, age) and how to triage them without KEV/EPSS | guide | Dependabot triage | github/advisory-database github-reviewed, KEV, EPSS repo | must not repeat ghsa-vs-cve-join-github-advisories-to-kev-and-epss (link it)
3. [spec] SPDX 3.0.1 vs CycloneDX 1.6/1.7 vulnerability blocks: one CVE in both, field by field | guide | teams emitting both SBOM formats | spdx-3-model 3.0.1 model/Security, CycloneDX bom-1.6/1.7 schema raw | must not repeat spdx-3-security-profile-..., cyclonedx-vex-analysis-state-...
- Live QA: both pages 200 with h1, 'Short answer' opening and per-post cover_hu image at ?v=3160166 (2026-12-02 ~10:08Z by sandbox clock). cover.jpg files match imageAlt.
