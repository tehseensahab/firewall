# Editorial log 2026-12-03

Run notes: guard OK (only today-dated post is pre-scheduled the-2026-security-hardening-checklist..., 09:00Z, committed 2026-11-16). DAILY.md news trial ended 2026-11-22 (ignored). GSC quick fixes already done (2026-11-02 log), skipped. Hub (vulnerability-prioritization-workflow-cve-record-to-patch-ticket) exists; both new posts link it. No timely post today: two timely CVE posts already this week (Drupal 11-30, GeoServer 12-01).

## Article A: ghsa-without-cve-triage-no-cve-github-advisories (security-operations, John Marshall) [cluster]
Primary keyword: ghsa without cve. Internal links: ghsa-vs-cve, vulnerability-prioritization-workflow (hub), cisa-kev-json-feed, epss-data-feed-columns, cisa-vulnrichment-ssvc.

| Claim | Primary source | Date | Status | Scope |
|---|---|---|---|---|
| 38,222 reviewed files, 1,296 withdrawn, 36,926 live, 3,693 no CVE alias, all with empty aliases | github/advisory-database 85ddf6c (data) | 2026-12-03 03:35Z | VERIFIED (computed) | github-reviewed only |
| Severity / ecosystem / 2026 (1,321) / no vector (1,146) / no fixed (685) splits | same | same | VERIFIED (computed, sums checked) | first affected package |
| 358 CWE-506; 349 Critical; 338 npm; 324 published 2020; 338 no fixed | same | same | VERIFIED (computed) | |
| 317 mention any CVE; 31 non-malware mention a KEV CVE; 5 example rows | same + KEV 2026.11.30 | same | VERIFIED (computed) | text match, not identity |
| 9 have nvd_published_at w/o CVE alias; GHSA-hh3j-9m59-p8vc refs NVD CVE-2024-8966 | same | same | VERIFIED (data) | |
| 1,242 of 1,297 non-malware 2026 no-CVE link to a repo security advisory URL | same | same | VERIFIED (computed) | URL regex |
| Buckets 358/31/1,245/227/1,832; bucket 4: 96 Crit, 131 High; npm 139, crates 43, PyPI 18, Go 15 | script run | 2026-12-03 | VERIFIED (run) | |
| KEV 1,810 entries all CVE IDs; EPSS 2026-12-02 416,792 rows all CVE IDs, model v2026.06.15 | kev-data, empiricalsec/epss_scores | 2026-11-30 / 2026-12-02 | VERIFIED (data) | |
| "GitHub is a CVE Numbering Authority (CNA) and is authorized to assign CVE identification numbers"; "you can request a CVE identification number from GitHub" | docs.github.com repository-security-advisories | undated page | VERIFIED (quote) | |
| "The GitHub Advisory Database includes EPSS scores from FIRST for advisories containing CVEs..."; "Our malware advisories are mostly about substitution attacks."; "Malware alerts do not contain a fix version" | docs.github.com github-advisory-database | undated | VERIFIED (quote) | |
| "Only advisories reviewed by GitHub trigger alerts." (malware alerts) | docs.github.com malware-alerts | undated | VERIFIED (quote) | |
Removed/qualified: no claim that GitHub later assigns CVEs (shallow clone, cannot measure) -> stated as limit.

## Article B: osv-git-ranges-commit-hashes-fixed-vs-limit-events (appsec, Craig Leslie) [spec]
Primary keyword: osv git ranges. Internal links: osv-schema-ranges, cve-affected-versions, linux-kernel-cve-records, vex-explained, vulnerability-prioritization-workflow (hub).

| Claim | Primary source | Date | Status | Scope |
|---|---|---|---|---|
| GIT definition, u<v parent relation, repo required, versions still required, one key per event, fixed-vs-limit paragraph, limit = rev-list X..Y incl X excl Y, implicit limit "*" | ossf/osv-schema docs/schema.md 513e3de (v1.9.3, 30 Nov 2026) | 2026-12-03 | VERIFIED (verbatim) | |
| Separate Git entry with no package recommended; versions under GIT are tags | same | same | VERIFIED (verbatim) | |
| POST /v1/query commit field; version must not be set; package optional | google.github.io/osv.dev/post-v1-query | undated | VERIFIED (quote) | |
| C/C++ no central package manager; submodules/vendoring; determineversion experimental | osv.dev blog 2023-07-20 | 2023-07-20 | VERIFIED (quote) | |
| Toy repo r1/r2/r3 results | demo run, Python 3.13, git 2.43 | 2026-12-03 | VERIFIED (run) | illustrative evaluator |
| PyPA 7,943 / 1,551 / 1,558 / 174 multi-fixed / 0 no-fixed / 0 limit; 1,555 introduced "0"; all 1,551 GIT entries share the affected object with an ECOSYSTEM range | pypa/advisory-database 6c98d1c | 2026-12-02 | VERIFIED (computed) | |
| OSS-Fuzz 4,128 / 4,108 / 4,108 / 581 / 265 / 0 limit; 4,097 OSS-Fuzz eco; 1,645 with versions | google/oss-fuzz-vulns f120110 | 2026-12-02 | VERIFIED (computed) | source files, not osv.dev exports |
| GHSA reviewed: 0 GIT ranges | github/advisory-database 85ddf6c | 2026-12-03 | VERIFIED (computed) | |
| PYSEC-2017-3 two fixed commits, ECOSYSTEM range, 45 versions | pypa data | same | VERIFIED (data) | |
Qualified: "spec now recommends" changed to "recommends" (could not confirm when section was added, shallow clone).

## Next-session candidates
1. [spec] OSV-Scanner on a C/C++ repo with submodules: how commit-level matching reports git submodule findings and what the output fields mean | guide | engineers scanning vendored code | google.github.io/osv-scanner docs (WebSearch), osv-schema docs/schema.md, oss-fuzz-vulns data | must not repeat osv-git-ranges-commit-hashes-fixed-vs-limit-events, osv-schema-ranges-...
2. [spec] SPDX 3.0.1 vs CycloneDX 1.6/1.7 vulnerability blocks: one CVE in both, field by field | guide | teams emitting both SBOM formats | spdx-3-model raw model/Security, CycloneDX bom-1.6/1.7 schema raw | must not repeat spdx-3-security-profile-..., cyclonedx-vex-analysis-state-...
3. [cluster] PyPA PYSEC vs GHSA vs CVE for PyPI: alias overlap, which IDs pip-audit reports, how to dedupe before KEV/EPSS join | guide | pip-audit / Dependabot double alerts | pypa/advisory-database (cloned today), github/advisory-database, KEV, EPSS | must not repeat ghsa-vs-cve-..., ghsa-without-cve-...
