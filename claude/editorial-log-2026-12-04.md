# Editorial log 2026-12-04

Run notes: DAILY.md hacking-news trial ended 2026-11-22 (normal prompt applies). GSC quick fixes already done (2026-11-02 log). Hub post exists (vulnerability-prioritization-workflow-cve-record-to-patch-ticket); both posts link to it. Timely cap: Drupal (11-30) and GeoServer (12-01) already used this week's 2 timely slots, so both articles are spec/cluster guides.

## Articles
- A [cluster] pysec-vs-ghsa-vs-cve-dedupe-pip-audit-before-kev-epss | security-operations | Craig Leslie | primary keyword: pysec vs ghsa
- B [spec] osv-scanner-git-submodules-include-git-root-commit-scanning | appsec | John Marshall | primary keyword: osv-scanner submodules

## Fact-check: Article A
Claim | Primary source | Source date | Status | Scope
PyPA advisories are OSV YAML; most collected from NVD CVE feed with heuristics + "a small amount of human triage" | pypa/advisory-database README (verbatim) | commit 6c98d1c, 2026-12-02 | VERIFIED | README
7,943 PYSEC, 272 withdrawn, 7,671 live; 7,601 CVE alias; 7,213 GHSA alias; 70 no CVE | vulns/*/*.yaml parsed | 6c98d1c | VERIFIED | computed
6,979 PyPI GHSA (reviewed), 265 withdrawn, 6,714 live, 6,316 with CVE, 398 without; aliases only CVE | github/advisory-database github-reviewed | bf333b9, 2026-12-04 | VERIFIED | computed
608 GHSAs aliased by >1 PYSEC | both DBs | as above | VERIFIED | computed
14,385 records -> 7,208 clusters; shape table (6,011/427/361/340/68/1); 495 PyPA-only, 701 GitHub-only; 430 no-CVE | union-find on id+aliases | as above | VERIFIED | computed
3 clusters hold 2 CVEs | computed | as above | VERIFIED | stated in Limits
GHSA-rvqx-wpfh-mfx7 lists langflow + langflow-base, alias CVE-2025-3248; PYSEC-2025-36 (langflow, CVE only), PYSEC-2026-380 (langflow-base, CVE+GHSA) | raw files | as above | VERIFIED | data values
PyPI JSON for langflow 1.2.0 returned GHSA-rvqx with aliases CVE-2025-3248, PYSEC-2025-36, PYSEC-2026-380 | pypi.org/pypi/langflow/1.2.0/json | 2026-12-04 | VERIFIED | live API
PyPI JSON docs: example "source": "osv"; withdrawn "contains the RFC 3339 timestamp" | docs.pypi.org/api/json (WebFetch) | 2026-12-04 | VERIFIED | docs give no prose for aliases/id
pip-audit 2.10.1 is latest on PyPI; default service pypi; _id_comparison_key PYSEC=1, CVE=2; first pass adds all PYSEC results; aliases auto=on for json | pip-audit 2.10.1 installed source | 2026-12-04 | VERIFIED | source read
langflow 1.2.0: 58 rows, 33 distinct ids/clusters, 25 PYSEC IDs twice, GHSA-j8f7-x8jm-wmm4 no CVE | our pip-audit run (JSON) | 2026-12-04 | VERIFIED | our run
mlflow 2.10.0 95->49; litellm 1.60.0 34->24; starlette 0.40.0 14->7 | our run + script | 2026-12-04 | VERIFIED | our run
langflow 1.2.0: 5 KEV clusters; EPSS values printed | script output vs KEV 2026.11.30, EPSS 2026-12-03 | as stated | VERIFIED | snapshot
6,781 distinct CVEs; 6,745 in EPSS; 192 >=0.1; 24 in KEV; 22 both; CVE-2026-102895 GHSA-only; CVE-2026-133968 PYSEC-only | computed | snapshot | VERIFIED | snapshot
No open pip-audit issue on duplicate IDs | github.com/pypa/pip-audit/issues open list (WebFetch) | 2026-12-04 | QUALIFIED | open issues page only; phrased "we found no open issue"
-s osv behaviour | api.osv.dev blocked by proxy | - | NOT VERIFIED | removed; post says not tested

## Fact-check: Article B
Claim | Primary source | Source date | Status | Scope
Docs: "will automatically scan git submodules and vendored directories"; root git dirs skipped by default; --include-git-root | google.github.io/osv-scanner/usage/scan-source (WebFetch) + docs/scan-source.md at v2.7.1 | 2026-12-04 | VERIFIED | docs
gitrepo disabled unless IncludeGitRoot; vendored ScanGitDir = !IncludeGitRoot; vendored disabled when OSVDevClient nil (CompareOffline) | pkg/osvscanner/scan.go + osvscanner.go at v2.7.1 (02f96a4) | 2026-11-09 | VERIFIED | source; same logic on main 2026-12-04
Flag usage "include scanning git root (non-submoduled) repositories", Value false | cmd/osv-scanner/scan/source/command.go v2.7.1 | 2026-11-09 | VERIFIED | source
Default presets lockfile, sbom, directory; directory = gitrepo + vendored | scan.go:218, command.go:89, presets.go:144 | v2.7.1 | VERIFIED | source
gitrepo FileRequired: base ".git" and IsDir; HEAD commit + submodule s.Expected; errors -> continue; location path.Join(input.Path, s.Path) | internal/scalibrextract/vcs/gitrepo/extractor.go v2.7.1 | v2.7.1 | VERIFIED | source
Only gitrepo enumerates submodules (grep "submodule" in Go source) | v2.7.1 tree grep | v2.7.1 | VERIFIED | source
go-git v5.19.3 pinned; status.Expected from idx entry before initialized check | go.mod + raw go-git v5.19.3 submodule.go | - | VERIFIED | source
Vendored names (11), extensions (6), MD5, threshold 0.15, cap 10,000, top match commit | vendored.go v2.7.1 | v2.7.1 | VERIFIED | source
Output: SourceTypeGit "git"; PackageInfo commit omitempty, ecosystem; table "GIT"; ShortCommitLen 8; SARIF uses full commit | results.go, table.go, results.go util, sarif.go v2.7.1 | v2.7.1 | VERIFIED | source
osv.dev /v1/query: "The commit hash to query for. If specified, version should not be set." | google.github.io/osv.dev/post-v1-query | 2026-12-04 | VERIFIED | docs
determineversion: "help users determine the likely version of their vendored C/C++ dependencies"; experimental | osv.dev blog | - | VERIFIED | docs
Docs warning "there may be vulnerabilities in their dependencies that could be excluded" | docs/supported_languages_and_lockfiles.md v2.7.1 | v2.7.1 | VERIFIED | docs
Runtime behaviour (actual scan output) | binary not runnable (release downloads + Go module downloads denied) | - | QUALIFIED | post states it is a source reading, gives commands to verify
Modern git submodule .git is a file | general Git behaviour | - | QUALIFIED | phrased "in a standard modern checkout ... normally"
jq/bash commands | illustrative, not run | - | QUALIFIED | labelled illustrative

## Next-session candidates
1. [cluster] pip-audit vs Dependabot vs osv-scanner on one requirements.txt: which IDs each reports and how to key one ticket per vulnerability | guide | teams running two Python scanners see mismatched counts | pypi.org JSON API (reachable from shell), pip-audit 2.10.1 source, github/advisory-database PyPI files, pypa/advisory-database | must not repeat pysec-vs-ghsa-vs-cve-dedupe-pip-audit-before-kev-epss, ghsa-vs-cve-join-...
2. [spec] OSV-Scanner JSON output fields: results, packages, groups.ids/aliases/max_severity, experimental_analysis called/unimportant, and how to turn them into tickets | guide | engineers parsing osv-scanner --format json | osv-scanner v2.7.1 pkg/models/results.go, docs/output.md (raw), osv-schema | must not repeat osv-scanner-git-submodules-..., osv-schema-ranges-...
3. [spec] SPDX 3.0.1 vs CycloneDX 1.6/1.7 vulnerability blocks: one CVE in both, field by field | guide | teams emitting both SBOM formats | spdx-3-model raw model/Security, CycloneDX bom-1.6/1.7 schema raw | must not repeat spdx-3-security-profile-..., cyclonedx-vex-analysis-state-... (overlap risk: keep it a side-by-side mapping)
