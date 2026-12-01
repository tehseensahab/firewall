# Editorial log 2026-12-01

Hacking-news trial (DAILY.md, 2026-11-08 to 2026-11-22) has ended; owner should review GSC for the [news] rows in INDEX.md. Normal SEO FOCUS rules applied today. GSC quick fixes were done 2026-11-02 (skipped).

## Articles
A. kev-multiple-products-resolve-entries-cve-affected-products | security-operations | John Marshall | [cluster]
B. geoserver-cve-2026-120705-cve-2026-129243-kev-wfs-chain-fixed-versions | appsec | Craig Leslie | [timely] (KEV add 2026-11-27; timely posts this week: Drupal 11-30 + this = 2)

## Topic selection
- Candidate 1 (KEV Multiple Products) picked as A. Candidates 2 (SPDX vs CycloneDX vuln blocks) and 3 (KEV before CVE record) deferred.
- KEV additions 2026-11-18..27 screened: LiteLLM CVE-2026-40217 (record from April, MITRE, only an x41 advisory ref), Mitel MiCollab x5, GeoServer x2. GeoServer chosen: widely deployed, GitHub CNA records + GHSA + vendor post, prior GeoServer KEV search demand.

## Fact-check: Article A
Claim | Primary source | Date | Status | Scope
- 89 of 1,808 entries product "Multiple Products"; Apple 55, Fortinet 7, GIGABYTE 4, Check Point 3, VMware 3, WSO2 2, Cleo 2, 13 vendors x1 | kev-data main known_exploited_vulnerabilities.json catalogVersion 2026.11.27 | read 2026-12-01 | VERIFIED (computed) | catalog
- dateAdded range 2021-11-03..2026-11-13; 19 added in 2026 | same | VERIFIED (computed)
- KEV schema product: "The vulnerability product", type string | kev-data known_exploited_vulnerabilities_schema.json | VERIFIED (verbatim)
- CVE schema product "Name of the affected product."; "'Custom' indicates that the version type is unspecified and should be avoided whenever possible." | cve-schema main CVE_Record_Format.json | VERIFIED (verbatim)
- All 89 have cvelistV5 records; 78 name >=1 product; 264 CVE-product pairs; 61 distinct vendor/product; 7 comma-packed; 11 n/a only, all assigner mitre, no ADP affected | cvelistV5 main records fetched 2026-12-01 + kev_multiple_products.py | VERIFIED (computed)
- Products-per-entry distribution 1:14, 2:13, 3:15, 4:11, 5:17, 6:7, 8:1 | same | VERIFIED (computed)
- Apple product counts macOS 52, iOS and iPadOS 43, watchOS 31, tvOS 26, Safari 21, visionOS 15, iOS 7, iPadOS 3 | same | VERIFIED (computed)
- Apple 287/288 version entries custom; 22 prose lessThan; CVE-2020-9859 example strings | same | VERIFIED (computed/verbatim)
- Non-Apple versionType: semver 80, custom 26, none 166 | same | VERIFIED (computed)
- Script output 332 rows: 314 cna_affected, 7 packed, 11 kev_shortDescription; 29 duplicate (cve,product) all Apple; CVE-2023-32434 macOS x3 | script run on 2026-12-01 data | VERIFIED (run)
- 9 of 11 n/a rows have vendor link; WSO2 CVE-2022-29464 and Zyxel CVE-2020-29583 NVD only | KEV notes | VERIFIED (computed)
- shortDescription quotes for CVE-2024-55956, CVE-2018-19320 | KEV | VERIFIED (verbatim)

## Fact-check: Article B
- KEV dateAdded 2026-11-27, dueDate 2026-11-30, ransomware Unknown, cwes (CWE-91/611/918; CWE-863), shortDescription quotes, vendorProject OSGeo | KEV 2026.11.27 | VERIFIED (verbatim)
- Record descriptions, CVSS 3.1 8.6 vector / CVSS 4.0 8.8 vector, CWE, affected ranges incl. GeoTools bounds under product geoserver, published 2026-11-30 by GitHub_M | cvelistV5 CVE-2026-120705.json, CVE-2026-129243.json | VERIFIED (verbatim)
- CISA-ADP SSVC active/yes/partial both | same records | VERIFIED
- Five-step chain, step names and severities; "upgrade to a supported release at least once a year..."; 3.0.x stable, 2.28.x maintenance | geoserver.github.io _posts/2026-11-23-cve-update.md (raw) | 2026-11-23 | VERIFIED (verbatim)
- 2.28.6 released 2026-10-19, "includes GeoTools 34.6", GeoServer Cloud 2.28.6; 3.0.2 GeoTools 35.2; 2.27.7 GeoTools 33.7; 16 CVEs listed in 2.28.6 post (14 besides the two KEV) | geoserver.github.io _posts/2026-10-19-*.md (raw) | VERIFIED
- CVE-2026-129242/129244/129245 records 404 on cvelistV5 main at ~05:00Z 2026-12-01 | curl | VERIFIED at time of check
- 5 GeoServer CVEs in KEV; CVE-2024-36401 name "OSGeo GeoServer GeoTools Eval Injection Vulnerability" | KEV | VERIFIED
- Log hunting patterns | derived from CVE text | QUALIFIED (labelled editorial)
- Third-party campaign naming (CSA research note "WeaveLotus") | not primary | REMOVED (not used)

## Notes
- geoserver.org unreachable from shell (000); used raw geoserver/geoserver.github.io _posts. Linked GitHub source for the 2.28.6 post (constructed geoserver.org URL not used).
- Covers: Tolga Ahmetler mailboxes (o_XfzXGPaiM), Annie Spratt Solent map (Uk3t05ndSng); previewed, no brands.

## Next-session candidates
1. [cluster] KEV entries listed before their CVE record exists: how often dateAdded precedes cveMetadata.datePublished, and handling the gap in joins (GeoServer CVE-2026-120705 is a fresh example: KEV 11-27, record 11-30) | guide | pipelines joining KEV to cvelistV5 | kev-data git history, cvelistV5 datePublished, delta.json | must not repeat kev-time-to-listing-..., cvelistv5-delta-json-...
2. [spec] SPDX 3.0.1 vs CycloneDX 1.6/1.7 vulnerability blocks: one CVE in both formats, field by field | guide | teams emitting both SBOM formats | spdx-3-model 3.0.1 model/Security, CycloneDX bom-1.6/1.7 schema raw, spdx-python-model | must not repeat spdx-3-security-profile-..., cyclonedx-vex-analysis-state-...
3. [cluster] CVE affected versionType audit: semver vs custom vs missing across cvelistV5 by CNA, and what it means for version matching | guide | scanner/SBOM matching engineers | cvelistV5 release zip, cve-schema versionType text | must not repeat kev-multiple-products-..., kev-vendorproject-...
- Live QA: both pages 200 with h1, opening paragraph and cover_hu image at ?v=5f4b702 (2026-12-01 ~05:20Z).
