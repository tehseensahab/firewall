# Editorial log 2026-11-30

Run notes: DAILY.md news trial ended 2026-11-22 (ignored). GSC quick fixes already done (log 2026-11-02), skipped. Hub exists; both posts link it. New week: Drupal is the 1st timely CVE post this week. Pre-scheduled post how-to-implement-zero-trust-without-rebuilding-your-network also carries today's date (owner queue, not a run post; guard not triggered).
Candidate ranking: Drupal install.php KEV pair (2 KEV adds 11-24/11-27, widely deployed CMS, Drupal SA primary) qualified as Article B. Candidate 2 (KEV cwes vs problemTypes) became Article A. Candidates 1 (SPDX vs CycloneDX) and 3 (KEV Multiple Products) carried forward.

## Article A: kev-cwes-field-vs-cve-record-problemtypes-cwe-disagreements (Craig Leslie, security-operations)
Fact-check (Claim | Primary source | Date | Status | Scope)
- KEV 2026.11.27, 1,808 entries | kev-data main JSON | fetched 2026-11-30 | VERIFIED | catalog
- cwes description + pattern ^CWE-([0-9])+$, not required | known_exploited_vulnerabilities_schema.json | 2026-11-30 | VERIFIED
- 1,806 records; CVE-2026-120705, CVE-2026-129243 missing | cvelistV5 raw main | 2026-11-30 | VERIFIED (point in time)
- Tally: equal CNA 691, equal ADP 609, partial 64 (superset 55/subset 9), disjoint ADP 137, disjoint CNA 24, KEV-only 106, KEV empty rec has 66, both empty 109 | kev_cwe_audit.py (Python 3.13) | VERIFIED (our run)
- 1,525 comparable; 85.2% equal; 10.6% disjoint; CNA agreement 691/723 = 95.6%, 24 = 3.3% | computed | VERIFIED
- 127 of 161 disjoint added 2021-2022; 206 distinct CWEs / 1,770 values; 119 multi-CWE entries; CNA CWE on 728, ADP on 866; 3 records with both (all equal) | computed | VERIFIED
- Top pairs (119->787 x22, 119->120 x9, 399->416 x5, 20->94 x5, 189->190 x5, 122->787 x4, 23->22 x4); CWE-119 on 88 KEV entries, 43 with other record CWE; CWE-399 on 18 | computed | VERIFIED
- CWE-119 usage DISCOURAGED "This CWE ID should not be used to map to real-world vulnerabilities" | cwe.mitre.org/data/definitions/119.html (CWE 5.0) | VERIFIED (usage line only; rationale text not read verbatim, not used)
- CWE-399 Grouping, PROHIBITED "this CWE ID must not be used to map to real-world vulnerabilities" | cwe.mitre.org/data/definitions/399.html | VERIFIED
- Example rows CVE-2026-132165, 81578, 85706, 88771 | KEV + cvelistV5 | VERIFIED
Removed/qualified: "back-filled with older CVEs" rewritten as "first two years, when many older CVEs went in"; no claim on where CISA sources cwes; CWE-264/189/19 category status not claimed (not verified).

## Article B: drupal-install-php-cve-2026-132165-cve-2026-136716-kev (John Marshall, appsec)
- SA-CORE-2026-017: 2026-11-18; "Highly critical 20 / 25 AC:Complex/..."; install.php reinstall -> takeover/RCE; settings.php partial mitigation; exploited on live sites from 2026-11-19 19:00 UTC; fixed 11.4.13/11.3.22/10.6.22; EOL branches; Anthropic OSS Scanner credit | drupal.org/sa-core-2026-017 | VERIFIED
- SA-CORE-2026-019: 2026-11-25; 21/25 AC:Basic; unusual/incomplete install states; "This is being exploited in the wild."; "If you have already secured the installer, you are not vulnerable."; user 1 checks | drupal.org/security/core listing | VERIFIED
- Affected ranges, CWE-306 / CWE-754, datePublished 2026-11-26T00:44Z | Drupal CNA records cvelistV5 | VERIFIED
- SA-019 fixed releases 10.6.23/11.3.23/11.4.14 | CNA lessThan bounds | QUALIFIED (advisory solution section not read; stated in Limits)
- CISA-ADP CVSS 8.1 AC:H / 9.8; SSVC active/no/total and active/yes/total | cvelistV5 ADP | VERIFIED
- KEV dateAdded 11-24/11-27, dueDate 11-27/11-30, forensicTriage Yes, ransomware Unknown, cwes CWE-636/CWE-754 | kev-data 2026.11.27 | VERIFIED
- EPSS 0.13979 (0.97216), 0.05461 (0.93528), 2026-11-29, v2026.06.15 | empiricalsec/epss_scores | VERIFIED
- install.php Apache/nginx/.htaccess/Composer snippets, curl checks, update.php note, "Do both" | drupal.org securing-the-installer-installphp doc | VERIFIED
- 11-19 press said no attacks reported | thehackernews.com 2026-11-19 | VERIFIED (context only)
- composer/drush/grep commands | labelled illustrative, not run
Covers: A Jorge Franganillo E0-pt-C9UwY (viewed, no brands); B joanna hall 08pqkB5Lud0 (viewed). imageAlt written from previews.

## Next-session candidates
1. [cluster] KEV "Multiple Products" entries: resolve the 89 rows to affected products via CVE affected[] and vendor notes links | guide | asset owners routing KEV tickets | kev-data JSON, cvelistV5 records, KEV notes links | must not repeat kev-vendorproject-product-names-..., kev-notes-field-...
2. [spec] SPDX 3.0.1 vs CycloneDX 1.6/1.7 vulnerability blocks: same CVE, both formats, field-by-field | guide | teams emitting both SBOM formats | spdx-3-model 3.0.1 model/Security, CycloneDX bom-1.6/1.7 schema raw, spdx-python-model | must not repeat spdx-3-security-profile-..., cyclonedx-vex-analysis-state-...
3. [cluster] KEV entries listed before their CVE record exists: how often dateAdded precedes cveMetadata.datePublished and how to handle the gap in a join | guide | pipelines joining KEV to cvelistV5 | kev-data git history, cvelistV5 datePublished, delta.json | must not repeat kev-time-to-listing-..., cvelistv5-delta-json-...
