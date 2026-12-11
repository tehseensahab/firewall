# Editorial log 2026-12-11 (Fri)

## Article
- **CVE ID Reserved: What It Means and How Long Until Published** | /posts/cve-id-reserved-meaning-time-to-publish-cve-services-api/ | security-operations | primary keyword: cve id reserved | secondary: reserved cve meaning, cve reserved but public, cve services api cve-id, dateReserved datePublished | byline Craig Leslie (previous: John Marshall)
- Tag: [cve-record]; extends cve-record-states (pos 2), which explicitly said "we did not test how the API presents them" (sentence replaced with a link to the new post).
- Shortlist: (1) this [cve-record]; (2) GCP/Azure metadata headers [ssrf-depth]; (3) DNS rebinding pinning [ssrf-depth]. Picked 1: last two runs were SSRF depth; this one fills a stated gap in the best-ranking post and has primary data at full-corpus scale.

## Information gain (top results for "CVE reserved status meaning": NVD vulnerability-status page, cve.org RBP policy PDF, oss-security 2016 threads, libc-alpha 2024 thread, archived MITRE 2017 blog, Tenable disclosure-gap blog)
1. Exact CVE Services behavior for a RESERVED ID (public /api/cve-id returns state + owning_cna "[REDACTED]", no dateUpdated; /api/cve 404 CVE_RECORD_DNE), read from source at commit be47745. None of the top results show the API shape.
2. Reserved-to-published gap computed on all 445,036 cvelistV5 records, by year and by 16 CNAs (median/p90/<=1d/>90d). Tenable only reports disclosure-to-NVD average (15.2 d) and no per-CNA view.
3. Measured advisory-before-CVE lag: 14,462 GHSA-CVE pairs, 27.3% CVE >1 day later, 36 citations with no record (ages 1-631 d).
4. Never-published rejections (4,241 of 4,999 in 2025-26) with bulk reason strings by CNA; ID-year vs reservation-year mismatch counts.
5. Runnable stdlib checker + triage playbook keyed on 72-hour rule (CNA Rules 4.2.1).

## Original artifacts (run this session)
- scripts/census.py over cvelistV5 release cve_2026-12-11_0000Z (2026-12-11_all_CVEs_at_midnight.zip.zip, 696 MB): 445,036 rows, 25 s.
- scripts/gaps.py (pandas): year table, per-CNA table, rejected-never-published stats.
- scripts/ghsa_join.py over github/advisory-database b36cfe3 (sparse clone github-reviewed + unreviewed, 4m39s; only reviewed used).
- cve_state.py run on CVE-2026-145478, CVE-2024-3094, CVE-2026-76632 against raw cvelistV5 main (output quoted in post). --api branch NOT run (cveawg.mitre.org proxy 403) and labelled untested.

## Fact-check table
| Claim | Verbatim / data value | Source | Date | Status |
|---|---|---|---|---|
| dateReserved meaning | "The date/time this CVE ID was reserved in the CVE automation workgroup services system. Disclaimer: This date reflects when the CVE ID was reserved, and does not necessarily indicate when..." | cve-schema main CVE_Record_Format.json | fetched 2026-12-11 | Verified |
| Only published/rejected metadata | definitions cveMetadataPublished, cveMetadataRejected | same | | Verified |
| ID states | constants CVE_STATES RESERVED/PUBLISHED/REJECTED/AVAILABLE; error "Valid states are: RESERVED, PUBLISHED, REJECTED" | cve-services be47745 src/constants/index.js, middleware/errorMessages.js | 2026-12-03 | Verified |
| Public redaction | comment "owning_org not included for ids in the RESERVED state"; code finalResult.owning_cna = '[REDACTED]' | cve-id.controller.js L289-345 | | Verified (code), live API not called |
| 404 for missing/AVAILABLE | `if (!result || result.state === AVAILABLE) return 404` | same L312-313 | | Verified |
| CVE_RECORD_DNE | "The cve record for the cve id does not exist." | cve.controller/error.js L18-23 | | Verified |
| Quota | "The new number of CVE IDs the organization is allowed to have in the RESERVED state at one time" | swagger.js L442 | | Verified |
| Transitions | "A published CVE cannot be moved back to the reserved state." / "A rejected CVE without a record can be moved to the reserved state." / "Reserved CVEs can be rejected with or without a record." | cvelib 1.8.0 cli.py | 2025-09-30 | Verified |
| 24h SHOULD / 72h MUST / 72h third-party SHOULD / reject unused / year rule | quotes in post | CNA Rules v4.2.1 PDF (WebFetch) | effective 2026-10-20 | Verified (4.5.1.6, 4.2.19 paraphrased) |
| RBP definition, delay sentence, v2.0.0 approved Aug 13 2026 | quotes in post | RBP-CVE-IDs-Policy.pdf (WebFetch) | 2026-08-13 | Verified; escalation paraphrased |
| GitHub CVE after advisory public; review up to 72 h | "We'll then publish the CVE details after you make your security advisory public." / "This process can take up to 72 hours..." | docs.github.com about-repository-security-advisories | stored copy 2026-11-24 | Verified |
| Year table | 2026 n=116,647 med 11.1 p75 38.0 p90 92.3 <=1d 27.4% <=7d 43.8% >90d 10.5%; 2025 n=48,150 med 18.0 ... | gaps.py | snapshot 2026-12-11 00:00Z | Computed |
| 237 negative gaps | count | gaps.py | | Computed, cause not investigated (stated) |
| Per-CNA table | 16 rows as in post | gaps.py | | Computed |
| GHSA join | 14,462 pairs; 14,392 PUBLISHED / 36 no record / 34 REJECTED; 53.8% same-day; 27.3% (3,925) late; >7d 2,342; >30d 871; late median 12.8 p90 62.2; GitHub_M 3,281, VulnCheck 501 of late; 18.9% CVE first | ghsa_join.py | | Computed; lag cause not established (stated) |
| No-record ages | min 1, median 181, max 631; <=14 d: 4; >90 d: 32 | ad hoc pandas | as of 2026-12-11 | Computed |
| Never-published rejections | corpus 7,244 of 19,512; 2025-26 4,241 of 4,999; median 153.3 d; >365 d 27.4%; fortinet 915 "Not used", VulnCheck 607, adobe 222 "...quota reclaim 2026-11-05"; Aug 406 / Oct 383 / Nov 491 | gaps.py + reasons pass | | Computed |
| ID year | 2026-published: 108,783 IDs 2026, 5,443 2025, 516 2019; 4,746 mismatched; 1,681 2026-ID/2025-res; 510 2019-ID/2026-res; VulnCheck 2,069 | ad hoc | | Computed |
| Removed/qualified | Claim that VulnCheck rejects within a day (only 5 cases) dropped; "means" -> "suggests" for same-day reservation; RBP-policy-vs-August-spike stated as timing only, no causation | | | |

## Links
- To: cve-record-states (parent), vulnerability-prioritization-workflow (hub), cvelistv5-delta-json, ghsa-vs-cve-join, ghsa-without-cve-triage.
- From: cve-record-states (replaced "we did not test" sentence), vulnerability-prioritization-workflow Step 1.

## Cover
- Unsplash exAIGxml9wM (Alfred Quartey, free), photo-1576707769315-01a7474de445; previewed, no logos.

## Next-session candidates
1. [ssrf-depth] GCP and Azure metadata protections: Metadata-Flavor / Metadata:true, X-Forwarded-For rejection, GKE metadata server, Azure IMDS | how-to | multi-cloud fetcher hardening after the SSRF post | cloud.google.com compute metadata docs, GKE Workload Identity docs, learn.microsoft.com Azure IMDS, google-auth / azure-identity source | must not repeat ssrf-explained, imdsv2-hop-limit, python-url-parsing-ssrf | per-cloud header/proxy table + which headers each SDK sends (read from source at tags) + which SSRF primitives (URL-only vs header control) each blocks.
2. [ssrf-depth] DNS rebinding defence in Python: pinning the validated IP with urllib3/requests/httpx transports (and Smokescreen) | how-to | the URL-parsing post's safe_get is HTTP-tested only | urllib3 docs (server_hostname/assert_hostname), httpx transport docs, OWASP SSRF cheat sheet, stripe/smokescreen README | must not repeat python-url-parsing-ssrf, ssrf-explained | local TLS lab with self-signed CA proving SNI + cert check against a pinned IP, plus a rebinding simulation.
3. [cve-record] CVE record dateUpdated churn: which edits change a record after publication (CNA vs ADP), and how scanners should re-ingest | explainer | engineers see "modified" records with no visible change | cve-schema, cvelistV5 deltaLog + git history, vulnrichment history | must not repeat cvelistv5-delta-json, cve-adp-containers, cve-id-reserved | diff census of one month of updates classified by container/field (CNA affected change vs ADP SSVC vs references only).
