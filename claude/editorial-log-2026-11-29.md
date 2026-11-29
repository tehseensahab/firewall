# Editorial log 2026-11-29

Run notes: DAILY.md hacking-news trial ended 2026-11-22 (ignored, normal prompt followed). GSC quick fixes already done (log 2026-11-02), skipped. Hub (vulnerability-prioritization-workflow-cve-record-to-patch-ticket) exists; both posts link it. Timely cap: 2 timely CVE posts already this week (11-23 vCenter, 11-24 Expressway), so Article B = spec explainer.

Candidates dropped at topic check: (2) exploit ref tag vs SSVC poc: too close to cve-reference-tags (11-28) and public-poc (11-19); (3) CISA-ADP CVSS supersession: overlaps "CNA and CISA-ADP disagree" section of cve-json-cvss-metrics. Replaced by SPDX 3.0.1 Security profile (primary model reachable via git clone).

## Article A: kev-vendorproject-product-names-cve-affected-cpe-join (Craig Leslie, security-operations)
Fact-check (Claim | Primary source | Date | Status | Scope)
- KEV 2026.11.27, 1,808 entries, dateReleased 2026-11-27T18:03:12.5733Z | kev-data main JSON | 2026-11-29 | VERIFIED | catalog
- vendorProject = "The vendor or project name for the vulnerability"; product = "The vulnerability product" | known_exploited_vulnerabilities_schema.json | 2026-11-29 | VERIFIED
- CVE affected.vendor description incl. "Can be 'N/A' if none of those apply." | cve-schema main CVE_Record_Format.json | 2026-11-29 | VERIFIED
- 1,806 records; CVE-2026-120705, CVE-2026-129243 404 | cvelistV5 raw main | 2026-11-29 | VERIFIED (point in time)
- 303 vendors, 758 pairs; vendor exact 875, key 1,070; n/a 626 (mitre 295, microsoft 90, adobe 55, cisco 37, redhat 28); named 1,180 -> 1,070; product exact 258; pair key 273; any CPE 458; CPE vendor key match 422; Multiple Products 89 (Apple 55); 7 KEV-internal collisions incl. U+202F in CVE-2025-54236 | kev_name_audit.py (in post) + helper | 2026-11-29 | VERIFIED (computed)
- Example rows (CVE-2022-41040, 2023-3519, 2021-21148, 2026-49869, 2026-8398) | cvelistV5 records | VERIFIED
- PHPMailer CVE-2016-10033 under vendor "PHP" | KEV JSON | VERIFIED
Removed/qualified: "concentrated in older or bulk-assigned records" removed (not measured); "most of them MITRE" -> "largest share".

## Article B: spdx-3-security-profile-cvss-epss-kev-ssvc-vex-json-ld (John Marshall, appsec)
- 13 classes; properties/cardinality; vocabularies; VEX/SSVC description text; not_affected MUST rule; EPSS publishedTime external restriction | spdx/spdx-3-model tag 3.0.1 (a745f63, 2024-12-12) model/Security | VERIFIED
- 3.1-rc1 tag exists; main (1d34e29, 2026-11-25) differs in wording + example fixes | git ls-remote, diff | VERIFIED
- 3.0.1 examples inconsistent ("locator" unprefixed, "security_exploited": "true") | 3.0.1 model md | VERIFIED
- JSON-LD output (decimals as strings, security_ prefixes, context URL, 8 graph nodes) | cve_to_spdx_security.py with spdx-python-model 0.0.6, Python 3.13 | VERIFIED (our run)
- Binding tests: 3 rejected, 5 accepted | negtests.py | VERIFIED (our run)
- CVE-2023-3519 CISA-ADP SSVC active/no/total v2.0.3; CVSS 9.8; KEV dateAdded 2023-07-19 | cvelistV5, kev-data | VERIFIED
- EPSS 0.84638/0.99799, 2026-11-28T12:00:21Z, v2026.06.15 | empiricalsec/epss_scores | VERIFIED
- VEX justification set same as OpenVEX/CSAF | prior cluster post + OpenVEX spec knowledge | QUALIFIED (not re-fetched today; same set documented in cyclonedx-vex post)
- SHACL validation NOT run (spdx3-validate needs spdx.org, blocked) | stated in Limits | QUALIFIED
Cover: none for B (candidates showed "madeforyou.com" sticker and K LINE container branding); theme placeholder. A: Jaclyn Baxter, K5ogQTtLb7s, viewed; alt matches image.

## Next-session candidates
1. [spec] SPDX 3.0.1 vs CycloneDX 1.6/1.7 vulnerability blocks: same CVE, both formats, field-by-field | guide | teams emitting both SBOM formats | spdx-3-model 3.0.1 model/Security, CycloneDX bom-1.6/1.7 schema raw, spdx-python-model | must not repeat spdx-3-security-profile-..., cyclonedx-vex-analysis-state-...
2. [cluster] KEV cwes field vs CVE record problemTypes: how often CISA's CWE equals the CNA/CISA-ADP CWE | guide | teams reporting KEV by weakness class | kev-data JSON (cwes), cvelistV5 problemTypes, vulnrichment README | must not repeat cisa-kev-json-feed-..., kev-catalog-changes-...
3. [cluster] KEV "Multiple Products" entries: resolve the 89 rows to affected products via CVE affected[] and vendor notes links | guide | asset owners routing KEV tickets | kev-data, cvelistV5 records, kev-notes-field post | must not repeat kev-vendorproject-product-names-..., kev-notes-field-...
